from utils import scraper

def test_scraper_logic():
    print("Testing Gainers Scraper...")
    gainers = scraper.scrape_yahoo_gainers()
    for g in gainers:
        print(g)
        
    print("\nTesting Losers Scraper...")
    losers = scraper.scrape_yahoo_losers()
    for l in losers:
        print(l)

if __name__ == "__main__":
    test_scraper_logic()
