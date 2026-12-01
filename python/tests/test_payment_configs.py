#!/usr/bin/env python3
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from dnse import DNSEClient


class PaymentConfigsClientTest(unittest.TestCase):
    def setUp(self):
        self.client = DNSEClient(api_key="key", api_secret="secret", base_url="https://example.test")
        self.calls = []

        def fake_request(method, path, **kwargs):
            self.calls.append((method, path, kwargs))
            return 200, "{}"

        self.client._request = fake_request

    def test_get_forwards_market_and_payment_type(self):
        result = self.client.get_payment_configs("0001179019", "STOCK", "callMargin")
        self.assertEqual((200, "{}"), result)
        self.assertEqual(
            (
                "GET",
                "/accounts/0001179019/payment-configs",
                {
                    "query": {"marketType": "STOCK", "paymentType": "callMargin"},
                    "version": "2026-01-01",
                    "dry_run": False,
                },
            ),
            self.calls[-1],
        )

    def test_put_forwards_body_without_client_validation(self):
        payload = {"enabled": True, "futureField": "forwarded-to-gateway"}
        result = self.client.put_payment_configs(
            "0001179019", "DERIVATIVE", "callMargin", payload, dry_run=True
        )
        self.assertEqual((200, "{}"), result)
        self.assertEqual("PUT", self.calls[-1][0])
        self.assertEqual("/accounts/0001179019/payment-configs", self.calls[-1][1])
        self.assertEqual(
            {"marketType": "DERIVATIVE", "paymentType": "callMargin"},
            self.calls[-1][2]["query"],
        )
        self.assertIs(payload, self.calls[-1][2]["body"])
        self.assertEqual("2026-01-01", self.calls[-1][2]["version"])
        self.assertTrue(self.calls[-1][2]["dry_run"])

    def test_position_call_margin_builds_expected_request(self):
        self.client.get_position_payment_configs(2509346, "STOCK", "callMargin")
        self.assertEqual("GET", self.calls[-1][0])
        self.assertEqual("/positions/2509346/payment-configs", self.calls[-1][1])
        self.assertEqual(
            {"marketType": "STOCK", "paymentType": "callMargin"},
            self.calls[-1][2]["query"],
        )

    def test_position_receiving_cash_put_builds_expected_request(self):
        payload = {"enabled": True}
        self.client.put_position_payment_configs(2419336, "STOCK", "receivingCash", payload)
        self.assertEqual("PUT", self.calls[-1][0])
        self.assertEqual("/positions/2419336/payment-configs", self.calls[-1][1])
        self.assertEqual(
            {"marketType": "STOCK", "paymentType": "receivingCash"},
            self.calls[-1][2]["query"],
        )
        self.assertIs(payload, self.calls[-1][2]["body"])

    def test_client_leaves_payment_route_validation_to_gateway(self):
        self.client.get_payment_configs("0001179019", "STOCK", "eod")
        self.assertEqual("eod", self.calls[-1][2]["query"]["paymentType"])

        self.client.get_payment_configs("0001179019", "STOCK", "unsupported")
        self.assertEqual("unsupported", self.calls[-1][2]["query"]["paymentType"])


if __name__ == "__main__":
    unittest.main()
