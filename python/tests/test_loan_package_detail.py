#!/usr/bin/env python3
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from dnse import DNSEClient


class LoanPackageDetailClientTest(unittest.TestCase):
    def test_detail_uses_single_id_path_and_expected_query_and_version(self):
        client = DNSEClient(api_key="key", api_secret="secret", base_url="https://example.test")
        calls = []

        def fake_request(method, path, **kwargs):
            calls.append((method, path, kwargs))
            return 200, '{"loanPackage":{"id":1769}}'

        client._request = fake_request
        result = client.get_loan_package_detail("0001179019", 1769, "STOCK", "ACB")
        self.assertEqual((200, '{"loanPackage":{"id":1769}}'), result)
        self.assertEqual([(
            "GET", "/accounts/0001179019/loan-packages/1769",
            {"query": {"marketType": "STOCK", "symbol": "ACB"},
             "version": "2026-01-01", "dry_run": False},
        )], calls)

        client.get_loan_package_detail("0001179019", 2279, "DERIVATIVE", "VN30F1M", dry_run=True)
        self.assertEqual("/accounts/0001179019/loan-packages/2279", calls[-1][1])
        self.assertEqual({"marketType": "DERIVATIVE", "symbol": "VN30F1M"}, calls[-1][2]["query"])
        self.assertTrue(calls[-1][2]["dry_run"])


if __name__ == "__main__":
    unittest.main()
