from utils.binance_fetcher import binance_fetcher
from utils import data_fetcher
import pandas as pd

import asyncio

async def test_chart_logic(symbol, period_value):
    print(f"Testing Chart Logic for {symbol} with period {period_value}...")
    
    # Logic from the cog
    is_crypto = False
    check_symbol = symbol.upper().replace('-', '')
    common_coins = ['BTC', 'ETH', 'SOL', 'XRP', 'DOGE', 'ADA', 'BNB']
    if check_symbol in common_coins or check_symbol.endswith('USDT'):
        is_crypto = True
        
    df = None
    if is_crypto:
        s = symbol.upper()
        if not s.endswith('USDT') and s in common_coins: s += 'USDT'
        
        p_to_i = {
            "1d": "15m",
            "5d": "1h", 
            "1mo": "4h",
            "3mo": "1d",
            "6mo": "1d",
            "1y": "1w",
            "ytd": "1d",
            "max": "1M"
        }
        interval = p_to_i.get(period_value, "1d")
        print(f"  -> Mapped to Binance Interval: {interval}")
        
        try:
            # Binance fetcher might be sync or async? It was sync in market_data.py (wrapped in to_thread)
            # Let's check binance_fetcher import.
            # In market_data.py it is: df = await asyncio.to_thread(binance_fetcher.binance_fetcher.get_historical_data, ...)
            # Here let's just assume it is sync for now or wrap it if needed.
            # Actually binance_fetcher.get_historical_data seems to remain sync based on earlier views.
            df = binance_fetcher.get_historical_data(s, interval=interval, limit=10)
            
            if df is not None:
                print("  -> Binance Fetch Success")
            else:
                print("  -> Binance Fetch Returned None (might be network, but not crash)")
        except Exception as e:
            print(f"  -> Binance Crash: {e}")

    else:
        # Stock Logic
        print(f"  -> Using Stock Logic (yfinance)")
        try:
             # This is the async one now
             df = await data_fetcher.get_historical_data(symbol, period=period_value)
             if df is not None:
                print("  -> Stock Fetch Success")
             else:
                print("  -> Stock Fetch Returned None")
        except Exception as e:
            print(f"  -> Stock Crash: {e}")

async def main():
    # Test Valid Cases from the Choices
    await test_chart_logic("ETH", "1mo")
    await test_chart_logic("BTC", "1d")
    await test_chart_logic("AAPL", "1y")

    # Test weird casing handling just in case (though choices enforce values)
    await test_chart_logic("sol", "5d")

if __name__ == "__main__":
    asyncio.run(main())
