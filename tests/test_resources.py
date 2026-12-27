
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from mcp.server.mcpserver.exceptions import ResourceError

from server import resources


class FakeMCPServer:
    """Capture registered resources and prompts without starting MCP."""

    def __init__(self):
        self.registered_resources = {}
        self.registered_prompts = {}

    def resource(self, uri, **metadata):
        def decorator(reader):
            self.registered_resources[str(uri)] = {
                "reader": reader,
                "metadata": metadata,
            }
            return reader
        return decorator

    def prompt(self, **metadata):
        def decorator(function):
            self.registered_prompts[metadata["name"]] = function
            return function
        return decorator


class ResourceTests(unittest.TestCase):

    def test_four_documentation_resources_are_defined(self):
        self.assertEqual(len(resources.DOC_RESOURCES), 4)

    def test_resource_uris_are_unique(self):
        uris = [item[0] for item in resources.DOC_RESOURCES]
        self.assertEqual(len(uris), len(set(uris)))

    def test_all_document_files_exist(self):
        for _, filename, _, _ in resources.DOC_RESOURCES:
            with self.subTest(filename=filename):
                self.assertTrue(
                    (resources.DOCS_DIR / filename).is_file()
                )

    def test_existing_document_can_be_read(self):
        filename = resources.DOC_RESOURCES[0][1]
        content = resources._read_doc(filename)

        self.assertIsInstance(content, str)
        self.assertTrue(content.strip())

    def test_missing_document_raises_resource_error(self):
        with tempfile.TemporaryDirectory() as temp_dir:
           with patch.object(                resources, "DOCS_DIR", Path(temp_dir)
            ):
                with self.assertRaises(ResourceError):
                    resources._read_doc("missing.md")

    def test_all_four_resources_are_registered(self):
        fake = FakeMCPServer()

        resources.register_resources(fake)

        self.assertEqual(
            len(fake.registered_resources), 4
        )

    def test_incident_summary_prompt_is_registered(self):
        fake = FakeMCPServer()

        resources.register_prompts(fake)

        self.assertIn(
            "summarize_incident",
            fake.registered_prompts,
        )

    def test_incident_summary_prompt_contains_required_fields(self):
        fake = FakeMCPServer()
        resources.register_prompts(fake)

        prompt = fake.registered_prompts["summarize_incident"]
        result = prompt("INC-TEST")

        self.assertIn("INC-TEST", result)
        self.assertIn("Root cause", result)
        self.assertIn("Actions taken", result)
        self.assertIn("Recommended next steps", result)
        self.assertIn("Keep the summary factual", result)


if __name__ == "__main__":
    unittest.main()
