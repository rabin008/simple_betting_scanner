#!/usr/bin/env python3
"""
League Odds Scanner - Compare odds across multiple bookmakers
Scrapes league matches from various bookmakers and compares moneyline odds
"""

from pinnacle_api import PinnacleAPI
from codere_api import CodereAPI
from luckia_api import LuckiaAPI
from betfair_api import BetfairAPI
from caliente_api import CalienteAPI
from novibet_api import NovibetAPI
from playdoit_api import PlayDoitAPI
from bet365_api import Bet365API
from betcris_api import BetcrisAPI
import re
from typing import Dict, List, Tuple
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from bs4 import BeautifulSoup
import time

class LeagueScanner:
    """Scans and compares odds across multiple bookmakers for league matches"""
    
    def __init__(self):
        # Initialize API instances
        self.pinnacle_api = PinnacleAPI()
        self.codere_api = CodereAPI()
        self.luckia_api = LuckiaAPI()
        self.betfair_api = BetfairAPI()
        self.caliente_api = CalienteAPI()
        self.novibet_api = NovibetAPI()
        self.playdoit_api = PlayDoitAPI()
        self.bet365_api = Bet365API()
        self.betcris_api = BetcrisAPI()
        
        # Define league URLs for each bookmaker
        self.leagues = {
            "pinnacle": "https://www.pinnacle.com/es/soccer/north-america-leagues-cup/matchups/#all",
            "codere": "https://apuestas.codere.mx/es_MX/t/50618/CONCACAF-Leagues-Cup",
            "luckia": "https://www.luckia.mx/apuestas/futbol/leagues-cup/501563/?date=sve",
            "betfair": "https://www.betfair.com/exchange/plus/es/fútbol/américa-del-norte-leagues-cup-apuestas-12250737",
            "caliente": "https://sports.caliente.mx/es_MX/t/29935/Leagues-Cup",
            "novibet": "https://www.novibet.mx/apuestas-deportivas/leagues-cup-2025/6544000/leagues-cup/leagues-cup/6544247",
            "playdoit": "https://www.playdoit.mx/#page=championship&championshipIds=10009&periodType=0",
            "bet365": "https://www.bet365.mx/#/AC/B1/C1/D1002/E119913149/F0/G40/",
            "betcris": "https://be.betcris.mx/es/apuestas-deportivas/ligas-de-mexico/america-del-norte/mexico-liga-mx/"
        }
    
    def scan_league(self):
        """Scan and display odds for Liga MX from all bookmakers."""
        print("\n=== Scanning Liga MX League (All Working Bookmakers) ===\n")
        
        # Comment out Betcris due to authentication requirements
        # print("\n--- BETCRIS ---")
        # print("Loading Betcris league page...")
        # betcris_matches = self._get_betcris_league_matches(self.leagues["betcris"])
        # self._display_league_odds(betcris_matches, "BETCRIS")
        
        print("\n--- PINNACLE ---")
        print("Loading Pinnacle league page...")
        pinnacle_matches = self._get_pinnacle_league_matches(self.leagues["pinnacle"])
        self._display_league_odds(pinnacle_matches, "PINNACLE")
        
        print("\n--- CODERE ---")
        print("Loading Codere league page...")
        codere_matches = self._get_codere_league_matches(self.leagues["codere"])
        self._display_league_odds(codere_matches, "CODERE")
        
        print("\n--- LUCKIA ---")
        print("Loading Luckia league page...")
        luckia_matches = self._get_luckia_league_matches(self.leagues["luckia"])
        self._display_league_odds(luckia_matches, "LUCKIA")
        
        print("\n--- BETFAIR ---")
        print("Loading Betfair league page...")
        betfair_matches = self._get_betfair_league_matches(self.leagues["betfair"])
        self._display_league_odds(betfair_matches, "BETFAIR")
        
        print("\n--- CALIENTE ---")
        print("Loading Caliente league page...")
        caliente_matches = self._get_caliente_league_matches(self.leagues["caliente"])
        self._display_league_odds(caliente_matches, "CALIENTE")
        
        print("\n--- NOVIBET ---")
        print("Loading Novibet league page...")
        novibet_matches = self._get_novibet_league_matches(self.leagues["novibet"])
        self._display_league_odds(novibet_matches, "NOVIBET")
        
        # Comment out PlayDoit due to iframe-based system
        # print("\n--- PLAYDOIT ---")
        # print("Loading PlayDoit league page...")
        # playdoit_matches = self._get_playdoit_league_matches(self.leagues["playdoit"])
        # self._display_league_odds(playdoit_matches, "PLAYDOIT")
        
        # Comment out Bet365 due to sophisticated anti-scraping measures
        # print("\n--- BET365 ---")
        # print("Loading Bet365 league page...")
        # bet365_matches = self._get_bet365_league_matches(self.leagues["bet365"])
        # self._display_league_odds(bet365_matches, "BET365")
        
        # Compare odds across bookmakers
        # self._compare_league_odds(pinnacle_matches, codere_matches, luckia_matches, betfair_matches, caliente_matches, novibet_matches)
    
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
                
                # Find odds in the moneyline section - only take first 3 odds (Home, Draw, Away)
                odds_elements = container.select('.price-r5BU0ynJha')
                all_odds = [elem.get_text(strip=True) for elem in odds_elements if elem.get_text(strip=True)]
                
                # Only take the first 3 odds for moneyline market
                odds = all_odds[:3] if len(all_odds) >= 3 else all_odds
                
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
    
    def _get_caliente_league_matches(self, url: str) -> List[Dict]:
        """Get matches from Caliente league page."""
        return self.caliente_api.get_league_matches(url)
    
    def _get_novibet_league_matches(self, url: str) -> List[Dict]:
        """Get matches from Novibet league page."""
        return self.novibet_api.get_league_matches(url)
    
    def _get_playdoit_league_matches(self, url: str) -> List[Dict]:
        """Get matches from PlayDoit league page."""
        return self.playdoit_api.get_league_matches(url)
    
    def _get_bet365_league_matches(self, url: str) -> List[Dict]:
        """Get matches from Bet365 league page."""
        return self.bet365_api.get_league_matches(url)
    
    def _get_betcris_league_matches(self, url: str) -> List[Dict]:
        """Get matches from Betcris league page."""
        return self.betcris_api.get_league_matches(url)
    
    def _display_league_odds(self, matches: List[Dict], source_name: str):
        print(f"\n{'='*80}")
        print(f"{source_name.upper()} ODDS")
        print(f"{'='*80}")
        if not matches:
            print("No matches found.")
            return
        for match in matches:
            print(f"\n🏆 {match['teams']}")
            
            # Handle Luckia and Novibet format (show only decimal odds)
            if 'decimal_odds' in match:
                decimal_odds = match['decimal_odds']
                if len(decimal_odds) >= 3:
                    print(f"   Home: {decimal_odds[0]}")
                    print(f"   Draw: {decimal_odds[1]}")
                    print(f"   Away: {decimal_odds[2]}")
                else:
                    print(f"   Odds: {', '.join(map(str, decimal_odds))}")
            # Handle other formats (Pinnacle, Codere, Betfair, Caliente)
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
    """Main function to run the league scanner."""
    print("=== Multi-Bookmaker League Odds Scanner ===")
    print("Display moneyline odds for Liga MX from multiple bookmakers\n")
    
    scanner = LeagueScanner()
    
    while True:
        print("\nOptions:")
        print("1. Scan Liga MX (All Working Bookmakers)")
        print("2. Exit")
        
        choice = input("\nEnter your choice (1-2): ").strip()
        
        if choice == "1":
            scanner.scan_league()
        elif choice == "2":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1 or 2.")

if __name__ == "__main__":
    main() 