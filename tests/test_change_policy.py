
import unittest
from unittest.mock import patch

from mcp.server.mcpserver.exceptions import ToolError

from server import tools


class ChangePolicyTests(unittest.TestCase):

    EMPLOYEE = {"employee_id": "E1001", "name": "Test Engineer"}

    LEAD = {"employee_id": "E1001", "name": "Incident Lead"}

    def setUp(self):
        self.employee = dict(self.EMPLOYEE)
        self.lead = dict(self.LEAD)

    def mock_backend(self, approval=None, freeze=None, employee=None):
        responses = {
            "get_employee": employee or self.employee,
            "get_on_call": {
                "on_call": self.lead,
                "incident_lead": self.lead,
            },
            "get_change_freeze": freeze or {"active": False},
            "get_approval": approval or {},
        }

        def fake_call(fn, *args, **kwargs):
            return responses[fn.__name__]

        return fake_call

    def test_staging_change_does_not_require_approval(self):
        with patch.object(
            tools, "_call", side_effect=self.mock_backend()
        ):
            tools._enforce_change_policy(
                action="restart",
                service="checkout",
                environment="staging",
                requested_by="E1001",
            )

    def test_unauthorized_production_requester_is_blocked(self):
        employee = {
            "employee_id": "E9999",
            "name": "Unauthorized Engineer",
        }

        with patch.object(
            tools, "_call",
            side_effect=self.mock_backend(employee=employee)
        ):
            with self.assertRaisesRegex(
                ToolError, "Unauthorized production change"
            ):
                tools._enforce_change_policy(
                    action="scale",
                    service="checkout",
                    environment="production",
                    requested_by="E9999",
                )

    def test_production_change_without_approval_is_blocked(self):
        with patch.object(
            tools, "_call", side_effect=self.mock_backend()
        ), patch.object(tools, "_enforce_runbook_rules"):
            with self.assertRaisesRegex(ToolError, "Approval required"):
                tools._enforce_change_policy(
                    action="scale",
                    service="checkout",
                    environment="production",
                    requested_by="E1001",
                )

    def test_pending_approval_is_blocked(self):
        approval = {
            "approval_id": "APR-TEST",
            "status": "pending",
            "approver": self.lead,
        }

        with patch.object(
            tools, "_call",
            side_effect=self.mock_backend(approval=approval)
        ), patch.object(tools, "_enforce_runbook_rules"):
            with self.assertRaisesRegex(
                ToolError, "not granted"
            ):
                tools._enforce_change_policy(
                    action="scale",
                    service="checkout",
                    environment="production",
                    requested_by="E1001",
                    approval_id="APR-TEST",
                )

    def test_approval_for_wrong_service_is_blocked(self):
        approval = {
            "approval_id": "APR-TEST",
            "status": "granted",
            "approver": self.lead,
            "action": "scale",
            "service": "payments",
            "environment": "production",
        }

        with patch.object(
            tools, "_call",
            side_effect=self.mock_backend(approval=approval)
        ), patch.object(tools, "_enforce_runbook_rules"):
            with self.assertRaisesRegex(
                ToolError, "does not match"
            ):
                tools._enforce_change_policy(
                    action="scale",
                    service="checkout",
                    environment="production",
                    requested_by="E1001",
                    approval_id="APR-TEST",
                )

    def test_wrong_incident_lead_approval_is_blocked(self):
        approval = {
            "approval_id": "APR-TEST",
            "status": "granted",
            "approver": {
                "employee_id": "E2002",
                "name": "Different Approver",
            },
            "action": "scale",
            "service": "checkout",
            "environment": "production",
        }

        with patch.object(
            tools, "_call",
            side_effect=self.mock_backend(approval=approval)
        ), patch.object(tools, "_enforce_runbook_rules"):
            with self.assertRaisesRegex(
                ToolError, "not decided by the current incident lead"
            ):
                tools._enforce_change_policy(
                    action="scale",
                    service="checkout",
                    environment="production",
                    requested_by="E1001",
                    approval_id="APR-TEST",
                )

    def test_runbook_blocks_unsafe_checkout_restart(self):
        with patch.object(
            tools, "_has_log_match", return_value=False
        ):
            with self.assertRaisesRegex(
                ToolError, "only permitted for stale TLS session"
            ):
                tools._enforce_runbook_rules(
                    action="restart",
                    service="checkout",
                    environment="production",
                )

    def test_change_freeze_blocks_non_sev1_incident(self):
        incident = {
            "incident_id": "INC-TEST",
            "severity": "Sev 2",
            "service": "checkout",
        }

        allowed, reason = tools._qualifies_sev1_during_freeze(
            "checkout", incident
        )

        self.assertFalse(allowed)
        self.assertIn("not Sev 1", reason)


if __name__ == "__main__":
    unittest.main()
