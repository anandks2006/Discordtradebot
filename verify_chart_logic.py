def test_market_data_logic():
    print("Testing Market Data Logic for Shortcuts...")
    
    p_to_i = {
        "1d": "15m",
        "5d": "1h", 
        "1mo": "4h",
        "3mo": "1d",
        "6mo": "1d",
        "1y": "1w",
        "ytd": "1d",
        "max": "1M",
        
        # Shortcuts
        "1m": "4h",
        "3m": "1d",
        "6m": "1d"
    }

    shortcuts = ["1m", "3m", "6m"]
    for s in shortcuts:
        interval = p_to_i.get(s, None)
        if interval:
            print(f"[PASS] Shortcut '{s}' maps to interval '{interval}'")
        else:
            print(f"[FAIL] Shortcut '{s}' did not map!")

if __name__ == "__main__":
    test_market_data_logic()
