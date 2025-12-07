import yfinance as yf
import asyncio
import aiohttp

async def get_ticker_details(symbol):
    """
    Fetches real-time price data for a single symbol using yfinance.
    Returns a dictionary with 'price', 'change', 'change_percent', etc.
    """
    def fetch():
        # Auto-append -USD if it looks like a crypto symbol and doesn't have a suffix
        formatted_symbol = symbol.upper()
        if not any(x in formatted_symbol for x in ['.', '-', '=']):
             # Basic heuristic: if it looks like a crypto ticker (e.g. BTC, ETH) try adding -USD
             # But first let's just try the raw symbol (could be US stock)
             pass

        ticker = yf.Ticker(formatted_symbol)
        
        try:
            # We use .info for richer metadata (currency, exchange) 
            # and .fast_info for the latest price (faster, often real-time).
            info = ticker.fast_info
            stats = ticker.info # This can be slower but gives us the name, currency, etc.
            
            price = info.last_price
            
            # Crypto Fallback
            if price is None:
                formatted_symbol = f"{symbol.upper()}-USD"
                ticker = yf.Ticker(formatted_symbol)
                info = ticker.fast_info
                stats = ticker.info
                price = info.last_price

            if price is None: 
                return None

            prev_close = info.previous_close
            change = price - prev_close
            change_percent = (change / prev_close) * 100
            
            # Extract useful metadata
            short_name = stats.get('shortName', stats.get('longName', formatted_symbol))
            currency = stats.get('currency', 'USD')
            exchange = stats.get('exchange', 'Unknown')
            
            return {
                "symbol": formatted_symbol.replace("-USD", ""),
                "ticker": formatted_symbol, # The actual ticker used
                "short_name": short_name,
                "price": price,
                "change": change,
                "change_percent": change_percent,
                "volume": info.last_volume,
                "currency": currency,
                "exchange": exchange,
                "market_state": "OPEN" if info.market_price else "DELAYED/CLOSED" # fast_info doesn't plainly give market state, vague proxy
            }
        except Exception as e:
            # print(f"Error fetching data for {symbol}: {e}")
            return None

    return await asyncio.to_thread(fetch)

async def search_symbol(query):
    """
    Uses Yahoo Finance Autocomplete to find symbols across global exchanges.
    """
    url = f"https://query2.finance.yahoo.com/v1/finance/search"
    params = {'q': query, 'news': 0, 'quotesCount': 5}
    
    async with aiohttp.ClientSession() as session:
        async with session.get(url, params=params, headers={'User-Agent': 'Mozilla/5.0'}) as resp:
            if resp.status == 200:
                data = await resp.json()
                quotes = data.get('quotes', [])
                results = []
                for q in quotes:
                    # Filter out weaker matches if needed, but keeping broadly is better for "all exchanges"
                    if 'symbol' in q:
                        results.append({
                            'symbol': q['symbol'],
                            'name': q.get('shortname', q.get('longname', 'Unknown')),
                            'exch': q.get('exchange', 'Unknown'),
                            'type': q.get('quoteType', 'Unknown')
                        })
                return results
    return []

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
            # Also key by the ticker if different, for easier lookups
            if res['ticker'] != res['symbol']:
                 data[res['ticker']] = res
    return data
