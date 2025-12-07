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
