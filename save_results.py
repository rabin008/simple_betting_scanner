#!/usr/bin/env python3
"""
Save parsed odds results to JSON file for analysis
"""

import json
from datetime import datetime
from league_scanner import LeagueScanner

def save_results_to_json():
    """Run the scanner and save results to JSON file."""
    print("Running scanner to collect fresh data...")
    
    scanner = LeagueScanner()
    
    # Collect data from each bookmaker
    results = {}
    
    # Pinnacle
    print("Collecting Pinnacle data...")
    pinnacle_matches = scanner._get_pinnacle_league_matches(scanner.leagues["pinnacle"])
    results["pinnacle"] = {
        "bookmaker": "Pinnacle",
        "matches": pinnacle_matches,
        "count": len(pinnacle_matches)
    }
    
    # Codere
    print("Collecting Codere data...")
    codere_matches = scanner._get_codere_league_matches(scanner.leagues["codere"])
    results["codere"] = {
        "bookmaker": "Codere",
        "matches": codere_matches,
        "count": len(codere_matches)
    }
    
    # Luckia
    print("Collecting Luckia data...")
    luckia_matches = scanner._get_luckia_league_matches(scanner.leagues["luckia"])
    results["luckia"] = {
        "bookmaker": "Luckia",
        "matches": luckia_matches,
        "count": len(luckia_matches)
    }
    
    # Betfair
    print("Collecting Betfair data...")
    betfair_matches = scanner._get_betfair_league_matches(scanner.leagues["betfair"])
    results["betfair"] = {
        "bookmaker": "Betfair",
        "matches": betfair_matches,
        "count": len(betfair_matches)
    }
    
    # Caliente
    print("Collecting Caliente data...")
    caliente_matches = scanner._get_caliente_league_matches(scanner.leagues["caliente"])
    results["caliente"] = {
        "bookmaker": "Caliente",
        "matches": caliente_matches,
        "count": len(caliente_matches)
    }
    
    # Novibet
    print("Collecting Novibet data...")
    novibet_matches = scanner._get_novibet_league_matches(scanner.leagues["novibet"])
    results["novibet"] = {
        "bookmaker": "Novibet",
        "matches": novibet_matches,
        "count": len(novibet_matches)
    }
    
    # Add metadata
    results["metadata"] = {
        "scraped_at": datetime.now().isoformat(),
        "total_bookmakers": 6,
        "total_matches": sum(results[bm]["count"] for bm in results if bm != "metadata")
    }
    
    # Save to JSON file
    filename = f"liga_mx_odds_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\nResults saved to: {filename}")
    print(f"Total matches collected: {results['metadata']['total_matches']}")
    
    # Print summary
    print("\nSummary:")
    for bookmaker, data in results.items():
        if bookmaker != "metadata":
            print(f"  {data['bookmaker']}: {data['count']} matches")
    
    return filename

if __name__ == "__main__":
    save_results_to_json() 