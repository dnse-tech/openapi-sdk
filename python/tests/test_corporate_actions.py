import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

SDK_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SDK_ROOT))

from dnse import DNSEClient


class CorporateActionsClientTest(unittest.TestCase):
    def test_response_and_error_are_returned_unchanged(self):
        for status, body in [
            (200, json.dumps({
                "corporateActions": [{
                    "symbol": "ACG", "name": "Dividend", "exDate": "2026-10-15",
                    "recordDate": "2026-10-16", "processDate": "", "description": "Payment",
                }],
                "pagination": {"pageIndex": 1, "pageSize": 1000, "totalRecords": 65},
            })),
            (400, ' {"code": "INVALID_INPUT", "message": "bad query"}\n'),
        ]:
            with self.subTest(status=status):
                client = DNSEClient(api_key="key", api_secret="secret", base_url="https://example.test")
                with patch.object(client, "_request", return_value=(status, body)) as request:
                    self.assertEqual((status, body), client.get_corporate_actions(
                        page=1, page_size=1000, time_range=30, version="2026-07-23",
                    ))
                    request.assert_called_once_with(
                        "GET", "/market/corporate-actions",
                        query={"page": 1, "page_size": 1000, "time_range": 30},
                        version="2026-07-23", dry_run=False,
                    )

    def test_example_prints_status_and_response_for_success_and_errors(self):
        spec = importlib.util.spec_from_file_location(
            "corporate_actions_example", SDK_ROOT / "marketdata-api/get_corporate_actions.py",
        )
        example = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(example)
        for status, response in [
            (200, {"corporateActions": [{
                "symbol": "ACG", "name": "Dividend", "exDate": "2026-10-15",
                "recordDate": "2026-10-16", "processDate": "", "description": "Payment",
            }], "pagination": {"pageIndex": 1, "pageSize": 1000, "totalRecords": 65}}),
            (400, {"message": "bad query"}),
            (200, {"message": "upstream error"}),
        ]:
            with self.subTest(status=status, response=response):
                output = io.StringIO()
                body = json.dumps(response)
                with patch.object(example, "DNSEClient") as client, contextlib.redirect_stdout(output):
                    client.return_value.get_corporate_actions.return_value = status, body
                    example.main()
                    client.return_value.get_corporate_actions.assert_called_once_with(
                        page=1, page_size=1000, time_range=30, dry_run=False,
                    )
                self.assertEqual(f"{status} {body}\n", output.getvalue())


if __name__ == "__main__":
    unittest.main()
