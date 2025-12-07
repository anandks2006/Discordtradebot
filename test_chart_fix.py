from utils import plotting, data_fetcher
import pandas as pd

import asyncio

async def test_chart_gen():
    print("Fetching History for AAPL...")
    df = await data_fetcher.get_historical_data("AAPL", period="1mo")
    if df is None or df.empty:
        print("Failed to fetch history.")
        return

    print("Generating Chart...")
    buf = plotting.create_chart(df, "AAPL")
    if buf:
        print("Chart generated successfully (Buffer size > 0).")
    else:
        print("Chart generation failed.")

if __name__ == "__main__":
    asyncio.run(test_chart_gen())
