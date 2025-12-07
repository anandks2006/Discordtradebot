import yfinance as yf
import json

def check_btc():
    t = yf.Ticker("BTC-USD")
    info = t.info
    keys = ['symbol', 'volume', 'marketCap', 'circulatingSupply', 'maxSupply', 'totalSupply']
    res = {k: info.get(k) for k in keys}
    print(json.dumps(res, indent=2))

if __name__ == "__main__":
    check_btc()
