import yfinance as yf
import asyncio

async def get_ticker_details(symbol):
    """
    Fetches real-time price data for a single symbol using yfinance.
    Returns a dictionary with 'price', 'change', 'change_percent', etc.
    """
    def fetch():
        ticker = yf.Ticker(symbol)
        # fast_info is generally faster for just price
        try:
            info = ticker.fast_info
            price = info.last_price
            prev_close = info.previous_close
            change = price - prev_close
            change_percent = (change / prev_close) * 100
            
            return {
                "symbol": symbol.upper(),
                "price": price,
                "change": change,
                "change_percent": change_percent,
                "volume": info.last_volume
            }
        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")
            return None

    return await asyncio.to_thread(fetch)

async def get_prices_batch(symbols):
    """
    Fetches data for multiple symbols.
    Returns a dict keyed by symbol.
    """
    tasks = [get_ticker_details(sym) for sym in symbols]
    results = await asyncio.gather(*tasks)
    
    data = {}
    for res in results:
        if res:
            data[res['symbol']] = res
    return data
