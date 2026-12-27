import unittest
from types import SimpleNamespace

from agent import core


class GeminiRetryTests(unittest.TestCase):

    def test_permanent_client_error_is_not_retryable(self):
        error = SimpleNamespace(
            code=400,
            message="Invalid request",
            details={}
        )

        retryable, reason = core._classify_gemini_error(error)

        self.assertFalse(retryable)
        self.assertEqual(reason, "permanent_client_error")

    def test_temporary_server_error_is_retryable(self):
        error = SimpleNamespace(
            code=500,
            message="Internal server error",
            details={}
        )

        retryable, reason = core._classify_gemini_error(error)

        self.assertTrue(retryable)
        self.assertEqual(reason, "transient_server_error")

    def test_per_minute_rate_limit_is_retryable(self):
        error = SimpleNamespace(
            code=429,
            message="Rate limit exceeded per minute",
            details={}
        )

        retryable, reason = core._classify_gemini_error(error)

        self.assertTrue(retryable)
        self.assertEqual(reason, "rate_limit")

    def test_daily_quota_exhaustion_is_not_retryable(self):
        error = SimpleNamespace(
            code=429,
            message="Daily quota exceeded",
            details={}
        )

        retryable, reason = core._classify_gemini_error(error)

        self.assertFalse(retryable)
        self.assertEqual(reason, "quota_exhausted")

    def test_unknown_429_is_not_retryable(self):
        error = SimpleNamespace(
            code=429,
            message="Request rejected",
            details={}
        )

        retryable, reason = core._classify_gemini_error(error)

        self.assertFalse(retryable)
        self.assertEqual(reason, "quota_exhausted")

    def test_retry_after_header_is_read(self):
        error = SimpleNamespace(
            response=SimpleNamespace(
                headers={"Retry-After": "5"}
            ),
            details={},
            message=""
        )

        delay = core._extract_retry_delay(error)

        self.assertEqual(delay, 5.0)

    def test_retry_delay_is_limited_to_maximum(self):
        error = SimpleNamespace(
            response=SimpleNamespace(
                headers={"Retry-After": "120"}
            ),
            details={},
            message=""
        )

        delay = core._extract_retry_delay(error)

        self.assertEqual(delay, core.MAX_RETRY_DELAY)


if __name__ == "__main__":
    unittest.main()