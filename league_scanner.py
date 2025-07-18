#!/usr/bin/env python3
"""
League Odds Scanner - Pinnacle, Codere, Luckia, and Betfair
Scrapes entire leagues and displays moneyline odds from multiple bookmakers
"""

from pinnacle_api import PinnacleAPI
from codere_api import CodereAPI
from luckia_api import LuckiaAPI
from betfair_api import BetfairAPI
import re
from typing import Dict, List
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from bs4 import BeautifulSoup
import time

class LeagueScanner:
    """Scans entire leagues and displays odds from Pinnacle, Codere, Luckia, and Betfair"""
    
    def __init__(self):
        self.pinnacle_api = PinnacleAPI()
        self.codere_api = CodereAPI()
        self.luckia_api = LuckiaAPI()
        self.betfair_api = BetfairAPI()
        # League URLs
        self.pinnacle_league_url = "https://www.pinnacle.com/es/soccer/mexico-liga-mx/matchups/#all"
        self.codere_league_url = "https://apuestas.codere.mx/es_MX/t/45349/Liga-MX"
        self.luckia_league_url = "https://www.luckia.mx/apuestas/futbol/liga-mx/55473/?date=sve"
        self.betfair_league_url = "https://www.betfair.com/exchange/plus/es/fútbol/méxico-liga-mx-apuestas-5627174"
    
    def scan_league(self):
        """Scan an entire league and display odds from Betfair."""
        print(f"\n=== Scanning Liga MX League (Betfair) ===")
        
        # Scan Pinnacle (COMMENTED OUT)
        # print("\n--- PINNACLE ---")
        # print("Loading Pinnacle league page...")
        # pinnacle_matches = self._get_pinnacle_league_matches(self.pinnacle_league_url)
        # self._display_league_odds(pinnacle_matches, "PINNACLE")
        
        # Scan Codere (COMMENTED OUT)
        # print("\n--- CODERE ---")
        # print("Loading Codere league page...")
        # codere_matches = self._get_codere_league_matches(self.codere_league_url)
        # self._display_league_odds(codere_matches, "CODERE")
        
        # Scan Luckia (COMMENTED OUT)
        # print("\n--- LUCKIA ---")
        # print("Loading Luckia league page...")
        # luckia_matches = self._get_luckia_league_matches(self.luckia_league_url)
        # self._display_league_odds(luckia_matches, "LUCKIA")
        
        # Scan Betfair
        print("\n--- BETFAIR ---")
        print("Loading Betfair league page...")
        betfair_matches = self._get_betfair_league_matches(self.betfair_league_url)
        self._display_league_odds(betfair_matches, "BETFAIR")
    
    def _get_pinnacle_league_matches(self, url: str) -> List[Dict]:
        """Get all matches from Pinnacle league page."""
        try:
            print("Scraping Pinnacle league page...")
            if not self.pinnacle_api._setup_driver():
                print("Could not set up browser driver for Pinnacle.")
                return []
            try:
                self.pinnacle_api.driver.get(url)
                wait = WebDriverWait(self.pinnacle_api.driver, 15)
                possible_selectors = [
                    '[data-test-id="event-row"]',
                    '.event-row',
                    '.match-row',
                    '[class*="event"]',
                    '[class*="match"]'
                ]
                matches_loaded = False
                for selector in possible_selectors:
                    try:
                        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
                        matches_loaded = True
                        print(f"Found matches using selector: {selector}")
                        break
                    except TimeoutException:
                        continue
                if not matches_loaded:
                    time.sleep(5)
                    print("Could not find standard match elements. Trying alternative approach...")
                
                # Print HTML snippet for debugging
                page_source = self.pinnacle_api.driver.page_source
                print("\n=== HTML SNIPPET FOR DEBUGGING ===")
                print("First 2000 characters of page source:")
                print(page_source[:2000])
                print("\n=== END HTML SNIPPET ===\n")
                
                # Save full page source to file for manual inspection
                with open("pinnacle_page_source.html", "w", encoding="utf-8") as f:
                    f.write(page_source)
                print("Full page source saved to 'pinnacle_page_source.html' for manual inspection")
                
                soup = BeautifulSoup(page_source, "lxml")
                matches = self._extract_pinnacle_matches_from_soup(soup)
                if matches:
                    print(f"Successfully scraped {len(matches)} matches from Pinnacle!")
                    return matches
                else:
                    print("No matches found in the rendered page.")
                    return []
            finally:
                self.pinnacle_api._cleanup_driver()
        except Exception as e:
            print(f"Error scraping Pinnacle league: {e}")
            return []
    
    def _extract_pinnacle_matches_from_soup(self, soup) -> List[Dict]:
        """Extract matches from Pinnacle league page."""
        matches = []
        
        # Try multiple selectors based on the actual HTML structure
        match_containers = soup.select('[data-test-id="moneyline"], .row-u9F3b9WCM3, .row-CTcjEjV6yK')
        print(f"Found {len(match_containers)} potential match containers")
        
        for container in match_containers:
            try:
                # Look for team names in the metadata section
                metadata = container.select_one('.metadata-ANkHTQFSEA')
                if not metadata:
                    continue
                
                # Find team names by selecting only the span elements to avoid duplicates
                team_elements = metadata.select('div > span.gameInfoLabel-EDDYv5xEfd')
                if len(team_elements) < 2:
                    continue
                
                team1 = team_elements[0].get_text(strip=True).replace(' (Partido)', '')
                team2 = team_elements[1].get_text(strip=True).replace(' (Partido)', '')
                teams = f"{team1} vs {team2}"
                
                # Find odds in the moneyline section
                odds_elements = container.select('.price-r5BU0ynJha')
                odds = [elem.get_text(strip=True) for elem in odds_elements if elem.get_text(strip=True)]
                
                print(f"Match: {teams} | Odds: {odds}")
                
                if teams and odds:
                    matches.append({
                        "teams": teams,
                        "odds": odds
                    })
                    
            except Exception as e:
                print(f"Error extracting match: {e}")
                continue
                
        return matches
    
    def _get_codere_league_matches(self, url: str) -> List[Dict]:
        """Get all matches from Codere league page."""
        return self.codere_api.get_league_matches(url)
    
    def _get_luckia_league_matches(self, url: str) -> List[Dict]:
        """Get all matches from Luckia league page."""
        return self.luckia_api.get_league_matches(url)
    
    def _get_betfair_league_matches(self, url: str) -> List[Dict]:
        """Get all matches from Betfair league page."""
        return self.betfair_api.get_league_matches(url)
    
    def _display_league_odds(self, matches: List[Dict], source_name: str):
        print(f"\n{'='*80}")
        print(f"{source_name.upper()} ODDS")
        print(f"{'='*80}")
        if not matches:
            print("No matches found.")
            return
        for match in matches:
            print(f"\n🏆 {match['teams']}")
            
            # Handle Luckia format (show only decimal odds)
            if 'decimal_odds' in match:
                decimal_odds = match['decimal_odds']
                if len(decimal_odds) >= 3:
                    print(f"   Home: {decimal_odds[0]}")
                    print(f"   Draw: {decimal_odds[1]}")
                    print(f"   Away: {decimal_odds[2]}")
                else:
                    print(f"   Odds: {', '.join(map(str, decimal_odds))}")
            # Handle other formats (Pinnacle, Codere)
            else:
                odds = match.get('odds', [])
                if len(odds) >= 3:
                    print(f"   Home: {odds[0]}")
                    print(f"   Draw: {odds[1]}")
                    print(f"   Away: {odds[2]}")
                else:
                    print(f"   Odds: {', '.join(odds)}")
    
    def run(self):
        print("=== Betfair League Odds Scanner ===")
        print("Display moneyline odds for Liga MX from Betfair\n")
        while True:
            print("\nOptions:")
            print("1. Scan Liga MX (Betfair)")
            print("2. Exit")
            choice = input("\nEnter your choice (1-2): ").strip()
            if choice == "1":
                self.scan_league()
            elif choice == "2":
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Please try again.")

def main():
    scanner = LeagueScanner()
    scanner.run()

if __name__ == "__main__":
    main() 