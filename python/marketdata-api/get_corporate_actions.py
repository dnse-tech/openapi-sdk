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

    status, body = client.get_corporate_actions(
        page=1,
        page_size=1000,
        time_range=30,
        dry_run=False,
    )
    print(status, body)


if __name__ == "__main__":
    main()
