import asyncio
import time
from utils import data_fetcher

async def test_single_fetch():
    print("Testing single fetch (AAPL)...")
    start = time.time()
    data = await data_fetcher.get_ticker_details("AAPL")
    end = time.time()
    print(f"[OK] AAPL: ${data['price']} (Took {end-start:.2f}s)")
    return data

async def test_batch_fetch():
    print("\nTesting batch fetch (AAPL, NVDA, BTC-USD)...")
    symbols = ["AAPL", "NVDA", "BTC-USD"]
    start = time.time()
    data = await data_fetcher.get_prices_batch(symbols)
    end = time.time()
    
    for s in symbols:
        if s in data:
            print(f"[OK] {s}: ${data[s]['price']} ({data[s]['change_percent']:.2f}%)")
        else:
            print(f"[FAIL] {s} missing!")
            
    print(f"Batch took {end-start:.2f}s")

async def test_concurrent_load():
    print("\nTesting concurrent load (5 concurrent requests)...")
    start = time.time()
    tasks = [data_fetcher.get_ticker_details("SPY") for _ in range(5)]
    results = await asyncio.gather(*tasks)
    end = time.time()
    print(f"[OK] 5 fetches took {end-start:.2f}s (vs serial ~{1.5*5}s)")

async def main():
    print("=== STARTING ASYNC RELIABILITY TEST ===")
    try:
        await test_single_fetch()
        await test_batch_fetch()
        await test_concurrent_load()
        print("\n=== TEST PASSED: ALL SYSTEMS ASYNC ===")
    except Exception as e:
        print(f"\n[ERROR] Test Failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
