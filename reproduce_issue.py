import yfinance as yf

try:
    print("Testing 'october to november'...")
    yf.Ticker("ETH").history(period="october to november")
except Exception as e:
    print(f"Caught exception: {e}")

try:
    print("Testing '2'...")
    yf.Ticker("ETH").history(period="2")
except Exception as e:
    print(f"Caught exception: {e}")
