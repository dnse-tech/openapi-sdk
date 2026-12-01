#!/usr/bin/env python3
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from dnse import DNSEClient


class DNSEClientTest(unittest.TestCase):
    def test_get_loan_packages_include_all_is_opt_in_and_backward_compatible(self):
        client = DNSEClient(
            api_key="key", api_secret="secret", base_url="https://example.test"
        )
        calls = []

        def fake_request(method, path, query=None, **kwargs):
            calls.append((method, path, dict(query), kwargs))
            return 200, "{}"

        client._request = fake_request
        client.get_loan_packages("0001179019", "STOCK", "ACB")
        client.get_loan_packages("0001179019", "STOCK", "ACB", include_all=True)
        client.get_loan_packages("0001179019", "DERIVATIVE", "41I1G9000", include_all=False)

        self.assertEqual("GET", calls[0][0])
        self.assertEqual("/accounts/0001179019/loan-packages", calls[0][1])
        self.assertEqual({"marketType": "STOCK", "symbol": "ACB"}, calls[0][2])
        self.assertEqual({"dry_run": False}, calls[0][3])
        self.assertEqual("true", calls[1][2]["includeAll"])
        self.assertEqual("false", calls[2][2]["includeAll"])
        with self.assertRaises(TypeError):
            client.get_loan_packages("0001179019", "STOCK", include_all="true")

    def test_get_loans_builds_expected_request(self):
        client = DNSEClient(
            api_key="key",
            api_secret="secret",
            base_url="https://example.test",
        )
        captured = {}

        def fake_request(method, path, query=None, **kwargs):
            captured.update(method=method, path=path, query=query, kwargs=kwargs)
            return 200, "{}"

        client._request = fake_request

        client.get_loans(
            account_no="0001179019",
            market_type="STOCK",
            loan_status="DISBURSED",
            disbursement_from="2026-06-01",
            disbursement_to="2026-07-31",
            due_date_from="2026-09-01",
            due_date_to="2026-12-31",
            position_id=9638,
            page_index=2,
            page_size=25,
        )

        self.assertEqual("GET", captured["method"])
        self.assertEqual("/accounts/0001179019/loans", captured["path"])
        self.assertEqual(
            {
                "marketType": "STOCK",
                "loanStatus": "DISBURSED",
                "disbursementFrom": "2026-06-01",
                "disbursementTo": "2026-07-31",
                "dueDateFrom": "2026-09-01",
                "dueDateTo": "2026-12-31",
                "positionId": 9638,
                "pageIndex": 2,
                "pageSize": 25,
            },
            captured["query"],
        )
        self.assertEqual({"dry_run": False}, captured["kwargs"])

    def test_get_pnl_reports_builds_expected_request(self):
        client = DNSEClient(api_key="key", api_secret="secret", base_url="https://example.test")
        captured = {}
        client._request = lambda method, path, query=None, **kwargs: captured.update(method=method, path=path, query=query, kwargs=kwargs) or (200, "{}")
        client.get_pnl_reports("0001179019", "STOCK", "2026-01-01", "2026-01-31", symbol="ACB", page_index=1, page_size=25, loan_package_id=9)
        self.assertEqual("GET", captured["method"])
        self.assertEqual("/accounts/0001179019/pnl-reports", captured["path"])
        self.assertEqual({"marketType":"STOCK", "fromDate":"2026-01-01", "toDate":"2026-01-31", "symbol":"ACB", "pageIndex":1, "pageSize":25, "loanPackageId":9}, captured["query"])
        self.assertEqual({"version":"2026-01-01", "dry_run":False}, captured["kwargs"])

    def test_get_corporate_actions_builds_expected_request(self):
        client = DNSEClient(
            api_key="key",
            api_secret="secret",
            base_url="https://example.test",
        )
        captured = {}

        def fake_request(method, path, query=None, **kwargs):
            captured.update(method=method, path=path, query=query, kwargs=kwargs)
            return 200, "{}"

        client._request = fake_request

        client.get_corporate_actions(page=1, page_size=1000, time_range=30)

        self.assertEqual("GET", captured["method"])
        self.assertEqual("/market/corporate-actions", captured["path"])
        self.assertEqual({"page": 1, "page_size": 1000, "time_range": 30}, captured["query"])
        self.assertEqual(
            {"version": None, "dry_run": False},
            captured["kwargs"],
        )

    def test_get_corporate_actions_omits_unspecified_query(self):
        client = DNSEClient(
            api_key="key",
            api_secret="secret",
            base_url="https://example.test",
        )
        captured = {}

        def fake_request(method, path, query=None, **kwargs):
            captured.update(method=method, path=path, query=query, kwargs=kwargs)
            return 200, "{}"

        client._request = fake_request

        client.get_corporate_actions()

        self.assertEqual("GET", captured["method"])
        self.assertEqual("/market/corporate-actions", captured["path"])
        self.assertIsNone(captured["query"])

    def test_get_loan_by_id_builds_expected_request(self):
        client = DNSEClient(
            api_key="key",
            api_secret="secret",
            base_url="https://example.test",
        )
        captured = {}

        def fake_request(method, path, query=None, **kwargs):
            captured.update(method=method, path=path, query=query, kwargs=kwargs)
            return 200, "{}"

        client._request = fake_request

        client.get_loan_by_id(
            account_no="0001179019",
            loan_id=7588,
            market_type="STOCK",
        )

        self.assertEqual("GET", captured["method"])
        self.assertEqual("/accounts/0001179019/loans/7588", captured["path"])
        self.assertEqual({"marketType": "STOCK"}, captured["query"])
        self.assertEqual(
            {"version": "2026-01-01", "dry_run": False},
            captured["kwargs"],
        )


if __name__ == "__main__":
    unittest.main()
