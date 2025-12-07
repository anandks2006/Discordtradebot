import mplfinance as mpf
import matplotlib.pyplot as plt
import pandas as pd
import yfinance as yf
import io
import asyncio
from datetime import datetime, timedelta

async def generate_chart(symbol, period="1mo", interval="1d", chart_type="candle"):
    """
    Generates a financial chart (candle or line) for the given symbol.
    Returns an io.BytesIO object containing the image.
    """
    def create_plot():
        try:
            # Add basic heuristic for crypto if symbol doesn't have suffix/is simple
            formatted_symbol = symbol.upper()
            if not any(x in formatted_symbol for x in ['.', '-', '=']):
                 # Check if it needs -USD appended by doing a quick history check
                 ticker = yf.Ticker(formatted_symbol)
                 hist = ticker.history(period="1d", interval="1d")
                 if hist.empty:
                     formatted_symbol = f"{symbol.upper()}-USD"
            
            ticker = yf.Ticker(formatted_symbol)
            df = ticker.history(period=period, interval=interval)
            
            if df.empty:
                return None

            # Create styling
            # Style: 'binance' style is popular for crypto, 'yahoo' for stocks. Let's use a custom dark style.
            mc = mpf.make_marketcolors(up='#00ff00', down='#ff0000', edge='inherit', wick='inherit', volume='in')
            s = mpf.make_mpf_style(marketcolors=mc, gridstyle=':', y_on_right=True, facecolor='#131722', figcolor='#131722', rc={'text.color': 'white', 'xtick.color': 'white', 'ytick.color': 'white', 'axes.labelcolor': 'white'})

            buf = io.BytesIO()
            
            title = f"{formatted_symbol} - {period.upper()} ({interval})"
            
            if chart_type == "candle":
                mpf.plot(df, type='candle', style=s, title=title, volume=True, savefig=buf)
            else:
                mpf.plot(df, type='line', style=s, title=title, volume=True, savefig=buf)
                
            buf.seek(0)
            return buf
        except Exception as e:
            print(f"Chart generation failed: {e}")
            return None

    return await asyncio.to_thread(create_plot)

async def generate_portfolio_chart(portfolio_data, period="1y", interval="1d"):
    """
    Generates a chart showing the historical value of the *current* portfolio holdings.
    """
    def create_plot():
        try:
            # 1. Fetch history for all symbols
            symbols = [item['symbol'] for item in portfolio_data]
            
            # Use 'tickers' string for yf.download
            # Note: We need to handle crypto fallbacks potentially, similar to individual chart.
            # For simplicity, we assume symbols effectively map to yfinance tickers.
            # We might need to correct them (e.g. BTC -> BTC-USD).
            ticks = []
            qty_map = {}
            for item in portfolio_data:
                sym = item['symbol']
                # Basic correction attempt if needed, though db should store correct ones
                formatted_sym = sym.upper()
                if not any(x in formatted_sym for x in ['.', '-', '=']):
                     # Heuristic: if it was stored as simple letters? 
                     # Actually, let's rely on data passed in, assuming it's valid ticker from DB
                     pass
                
                # Check if it needs -USD (e.g. if user added BTC but db has BTC)
                # Ideally DB has BTC-USD. 
                # To be safe, let's just use what is there and if it fails, yfinance will warn.
                ticks.append(sym)
                qty_map[sym] = item['quantity']
                
            if not ticks:
                return None

            # Download all at once
            data = yf.download(ticks, period=period, interval=interval, group_by='ticker', progress=False)
            
            if data.empty:
                return None
                
            # data structure:
            # If multiple tickers: MultiIndex columns (Ticker, PriceType)
            # If single ticker: Index columns (PriceType)
            
            # Construct total value series
            total_value_series = None
            
            if len(ticks) == 1:
                # Single ticker case
                close_prices = data['Close']
                total_value_series = close_prices * qty_map[ticks[0]]
            else:
                # Multi ticker case
                # Initialize with 0
                # We need to sum (Price * Qty) for each ticker
                # We need a common index. yf.download aligns them usually.
                
                # Create a DataFrame for values
                val_df = pd.DataFrame(index=data.index)
                
                for ticker in ticks:
                    # Accessing specific ticker data
                    try:
                        prices = data[ticker]['Close']
                        val_df[ticker] = prices * qty_map.get(ticker, 0)
                    except KeyError:
                        # Ticker might have failed or data structure varies
                        continue
                        
                # Sum row-wise
                total_value_series = val_df.sum(axis=1)

            # Drop NaNs
            total_value_series = total_value_series.dropna()
            
            if total_value_series.empty:
                return None

            # Plotting
            mc = mpf.make_marketcolors(up='#00ff00', down='#ff0000', edge='inherit', wick='inherit', volume='in')
            s = mpf.make_mpf_style(marketcolors=mc, gridstyle=':', y_on_right=True, facecolor='#131722', figcolor='#131722', rc={'text.color': 'white', 'xtick.color': 'white', 'ytick.color': 'white', 'axes.labelcolor': 'white'})

            buf = io.BytesIO()
            
            # We use mpf.plot with a simple series (converted to DF with 'Close' col for mpf to accept it?)
            # or just plt for a simple line. mpf is good for style consistency.
            # To use mpf.plot, we need a DF with Open, High, Low, Close.
            # Since we only have 'Total Value', we can fake OHLC or just use matplotlib properly.
            # Let's use matplotlib with the same style colors manually for simplicity on a line chart.
            
            plt.style.use('dark_background')
            fig, ax = plt.subplots(figsize=(12, 6))
            fig.patch.set_facecolor('#131722')
            ax.set_facecolor('#131722')
            
            ax.plot(total_value_series.index, total_value_series.values, color='#00ff00', linewidth=1.5)
            
            ax.set_title(f"Portfolio Value (Current Holdings) - {period.upper()}", color='white')
            ax.grid(True, color='gray', linestyle=':', alpha=0.3)
            ax.tick_params(colors='white')
            
            # Format Y axis as currency
            # ax.yaxis.set_major_formatter('${x:1.2f}') # Simple matplotlib format
            
            plt.savefig(buf, format='png', bbox_inches='tight')
            plt.close(fig)
            
            buf.seek(0)
            return buf
            
        except Exception as e:
            print(f"Portfolio chart error: {e}")
            return None

    return await asyncio.to_thread(create_plot)
