from utils import data_fetcher, sentiment
import asyncio
import feedparser

async def test_batch_structure():
    print("Testing Batch Structure...")
    symbols = ["BTC", "AAPL"]
    data = await data_fetcher.get_prices_batch(symbols)
    
    print(f"Returned Data Keys: {list(data.keys())}")

    # Check BTC
    if "BTCUSDT" in data or "BTC" in data:
        item = data.get("BTCUSDT") or data.get("BTC")
        if isinstance(item, dict) and 'price' in item and 'change_percent' in item:
            print(f"  [OK] BTC: {item}")
        else:
            print(f"  [FAIL] BTC: Invalid structure {item}")
    else:
        print("  [FAIL] BTC data missing")
        
    # Check AAPL
    if "AAPL" in data:
        item = data["AAPL"]
        if isinstance(item, dict) and 'price' in item and 'change_percent' in item:
            print(f"  [OK] AAPL: {item}")
        else:
            print(f"  [FAIL] AAPL: Invalid structure {item}")
    else:
         print("  [FAIL] AAPL data missing")

def test_sentiment_logic():
    print("\nTesting Sentiment Logic...")
    symbol = "TSLA"
    rss_url = f"https://feeds.finance.yahoo.com/rss/2.0/headline?s={symbol}"
    print(f"  Fetching RSS: {rss_url}")
    feed = feedparser.parse(rss_url)
    
    if feed.entries:
        print(f"  [OK] Fetched {len(feed.entries)} items.")
        title = feed.entries[0].title
        label, score = sentiment.analyze_sentiment(title)
        print(f"  Sample Analysis: '{title[:30]}...' -> {label} ({score})")
    else:
        print("  [WARN] No entries found (Is network ok?).")

if __name__ == "__main__":
    asyncio.run(test_batch_structure())
    test_sentiment_logic()
