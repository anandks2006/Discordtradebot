from utils import sec_fetcher

def test_sec():
    print("Fetching Latest SEC Filings...")
    filings = sec_fetcher.get_corporate_insiders()
    
    if filings:
        print(f"Success! Fetched {len(filings)} filings.")
        print(f"Latest: {filings[0]['title']} ({filings[0]['date']})")
    else:
        print("Failed to fetch filings (Result empty).")

if __name__ == "__main__":
    test_sec()
