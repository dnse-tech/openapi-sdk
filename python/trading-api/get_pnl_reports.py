#!/usr/bin/env python3
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from dnse import DNSEClient


def main():
    client = DNSEClient(
        api_key="replace-with-api-key",
        api_secret="replace-with-api-secret",
        base_url="https://openapi.dnse.com.vn",
    )

    status, body = client.get_pnl_reports(
        account_no="0001179019",
        market_type="STOCK",
        from_date="2026-01-01",
        to_date="2026-01-31",
        symbol="ACB",
        page_index=0,
        page_size=100,
        dry_run=False,
    )
    print(status, body)


if __name__ == "__main__":
    main()
