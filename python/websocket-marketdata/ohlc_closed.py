"""
Market data subscription example.

Demonstrates:
- Subscribing to completed OHLCV candles with a chosen resolution

This example shows how to receive real-time market data for multiple symbols.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import asyncio
from datetime import datetime

from dnse import TradingClient
from dnse.websocket.models import Ohlc


async def main():
    # Set DNSE_API_KEY and DNSE_API_SECRET in your environment before running.
    # Initialize client
    encoding = "msgpack"  # json or msgpack
    resolution = "1"  # 1, 3, 5, 15, 30, 1H, 1D, 1W
    client = TradingClient(
        api_key=os.environ["DNSE_API_KEY"],
        api_secret=os.environ["DNSE_API_SECRET"],
        base_url="wss://ws-openapi-uat.dnse.com.vn",
        encoding=encoding,
    )

    def handle_ohlc(ohlc: Ohlc):
        received_at = datetime.fromtimestamp(ohlc.receivedAt).strftime("%H:%M:%S.%f")[:-3] if ohlc.receivedAt else "N/A"
        print(f"[{received_at}] OHLC: {ohlc}")

    # Connect to gateway
    print("Connecting to WebSocket gateway...")
    await client.connect()
    print(f"Connected! Session ID: {client._session_id}\n")

    print(f"Subscribing to ohlc closed for SSI, VN30F1M and VN30 (resolution={resolution})...")
    await client.subscribe_ohlc_closed(
        ["SSI", "VN30F1M", "VN30"], resolution=resolution,
        on_ohlc=handle_ohlc, encoding=encoding,
    )

    print("\nReceiving market data (will run for 1 hour)...\n")

    # Run for 8H to collect data
    # In a real application, you might run indefinitely or until a specific condition
    await asyncio.sleep(8 * 60 * 60)

    # Disconnect gracefully
    print("\n\nDisconnecting...")
    await client.disconnect()
    print("Disconnected!")


if __name__ == "__main__":
    asyncio.run(main())
