import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent

ua = UserAgent()

def get_headers():
    return {
        'User-Agent': ua.random,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Referer': 'https://www.google.com/'
    }

def debug_yahoo_gainers():
    url = "https://finance.yahoo.com/markets/stocks/gainers/"
    try:
        print(f"Fetching {url}...")
        response = requests.get(url, headers=get_headers(), timeout=10)
        print(f"Status Code: {response.status_code}")
        
        soup = BeautifulSoup(response.text, 'html.parser')
        rows = soup.find_all('tr')
        print(f"Found {len(rows)} rows.")
        
        for i, row in enumerate(rows[:3]): # Print first 3 rows
            cols = row.find_all('td')
            print(f"Row {i} has {len(cols)} columns.")
            col_texts = [c.text.strip() for c in cols]
            print(f"  Col Texts: {col_texts}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug_yahoo_gainers()
