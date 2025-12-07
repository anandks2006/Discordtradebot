import asyncio
from utils import data_fetcher
import time

async def verify_shortcuts():
    print("=== Verifying 'm' Shortcut in data_fetcher ===")
    
    shortcuts = ["1m", "3m", "6m"]
    
    for s in shortcuts:
        print(f"Requesting period='{s}'...")
        result = await data_fetcher.get_historical_data("ETH-USD", period=s)
        if result is not None and not result.empty:
            print(f"[PASS] Successfully fetched data for period='{s}'")
        else:
            print(f"[FAIL] Failed to fetch data for period='{s}'")

    print("\n--- Testing Invalid Shortcut '2m' (should be invalid) ---")
    result = await data_fetcher.get_historical_data("ETH-USD", period="2m")
    if result is None:
        print("[PASS] Correctly rejected '2m' (not in valid map)")
    else:
        print("[FAIL] '2m' was accepted!")

if __name__ == "__main__":
    asyncio.run(verify_shortcuts())
