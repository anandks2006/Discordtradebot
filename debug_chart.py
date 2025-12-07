import asyncio
import sys
import os

# Ensure we can import utils
sys.path.append(os.getcwd())

from utils import data_fetcher, plotting, binance_fetcher

async def test_chart_stock():
    print("Testing Stock Chart (AAPL)...")
    try:
        df = await data_fetcher.get_historical_data("AAPL", period="1mo")
        print(f"Stock DF Shape: {df.shape if df is not None else 'None'}")
        
        if df is not None:
             buf = plotting.create_chart(df, "AAPL")
             print(f"Chart Buffer: {len(buf.getvalue()) if buf else 'None'} bytes")
    except Exception as e:
        print(f"Stock Error: {e}")
        import traceback
        traceback.print_exc()

async def test_chart_crypto():
    print("\nTesting Crypto Chart (BTC)...")
    try:
        # Simulate logic in market_data.py
        s = "BTCUSDT"
        from utils import binance_fetcher
        df = binance_fetcher.binance_fetcher.get_historical_data(s, interval="4h")
        print(f"Crypto DF Shape: {df.shape if df is not None else 'None'}")
        
        if df is not None:
             buf = plotting.create_chart(df, "BTC")
             print(f"Chart Buffer: {len(buf.getvalue()) if buf else 'None'} bytes")
    except Exception as e:
        print(f"Crypto Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_chart_stock())
    asyncio.run(test_chart_crypto())
