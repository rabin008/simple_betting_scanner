#!/usr/bin/env python3
"""
Novibet API - Web scraping for Novibet odds
Scrapes league matches from Novibet's sports betting platform
"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time
from typing import Dict, List

class NovibetAPI:
    """Scrapes odds from Novibet's sports betting platform"""
    
    def __init__(self):
        self.driver = None
    
    def _setup_driver(self) -> bool:
        """Set up Chrome driver for web scraping."""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            return True
        except Exception as e:
            print(f"Error setting up Novibet driver: {e}")
            return False
    
    def _cleanup_driver(self):
        """Clean up the Chrome driver."""
        if self.driver:
            try:
                self.driver.quit()
            except Exception as e:
                print(f"Error cleaning up Novibet driver: {e}")
            finally:
                self.driver = None
    
    def get_league_matches(self, url: str) -> List[Dict]:
        """Get league matches from Novibet."""
        try:
            self._setup_driver()
            print(f"Loading Novibet page: {url}")
            
            self.driver.get(url)
            
            # Wait longer for dynamic content to load
            print("Waiting for page to load...")
            time.sleep(10)  # Wait 10 seconds for dynamic content
            
            # Wait for specific elements to appear
            try:
                WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "div.eventRow"))
                )
                print("Page loaded successfully")
            except TimeoutException:
                print("Timeout waiting for page elements")
            
            # Get page source after waiting
            page_source = self.driver.page_source
            print(f"Page source length: {len(page_source)}")
            
            # Save page source for debugging
            with open("novibet_page_source.html", "w", encoding="utf-8") as f:
                f.write(page_source)
            print("Saved page source to novibet_page_source.html")
            
            # Print a snippet of the HTML
            print(f"HTML snippet: {page_source[:2000]}")
            
            soup = BeautifulSoup(page_source, 'html.parser')
            matches = self._extract_matches_from_soup(soup)
            
            return matches
            
        except Exception as e:
            print(f"Error getting Novibet league matches: {e}")
            return []
        finally:
            self._cleanup_driver()
    
    def _extract_matches_from_soup(self, soup) -> List[Dict]:
        """Extract matches from Novibet league page."""
        matches = []
        
        # Look for match rows using the eventRow class
        match_rows = soup.select('div.eventRow')
        print(f"Found {len(match_rows)} potential match rows")
        
        for row in match_rows:
            try:
                # Extract team names from the home and away divs
                home_team_elem = row.select_one('div.eventRow_home span.u-text-ellipsis')
                away_team_elem = row.select_one('div.eventRow_away span.u-text-ellipsis')
                
                if not home_team_elem or not away_team_elem:
                    continue
                
                team1 = home_team_elem.get_text(strip=True)
                team2 = away_team_elem.get_text(strip=True)
                
                # Look for American odds in the marketBetItem_price spans
                # These are the actual odds, not the eventRow_numMarkets
                all_american_odds = []
                odds_elements = row.select('span.marketBetItem_price')
                
                for odds_elem in odds_elements:
                    odds_text = odds_elem.get_text(strip=True)
                    if odds_text.startswith('+') or odds_text.startswith('-'):
                        all_american_odds.append(odds_text)
                
                # Only take the first 3 odds for moneyline market (Home, Draw, Away)
                american_odds = all_american_odds[:3] if len(all_american_odds) >= 3 else all_american_odds
                
                print(f"Found {len(all_american_odds)} American odds for {team1} vs {team2}: {all_american_odds}")
                print(f"Using first 3 for moneyline: {american_odds}")
                
                # Convert American odds to decimal
                decimal_odds = []
                for american_odd in american_odds:
                    try:
                        decimal_odd = self._american_to_decimal(american_odd)
                        decimal_odds.append(decimal_odd)
                    except Exception as e:
                        print(f"Error converting {american_odd} to decimal: {e}")
                
                # If we found odds, create the match
                if decimal_odds:
                    match = {
                        'teams': f"{team1} vs {team2}",
                        'team1': team1,
                        'team2': team2,
                        'american_odds': american_odds,
                        'decimal_odds': decimal_odds,
                        'bookmaker': 'Novibet'
                    }
                    matches.append(match)
                    print(f"Extracted match: {team1} vs {team2}")
                    print(f"  American odds: {american_odds}")
                    print(f"  Decimal odds: {decimal_odds}")
                else:
                    print(f"Could not find odds for: {team1} vs {team2}")
                
            except Exception as e:
                print(f"Error extracting match from row: {e}")
                continue
        
        print(f"Successfully extracted {len(matches)} matches from Novibet")
        return matches
    
    def _american_to_decimal(self, american_odds: str) -> float:
        """Convert American odds to decimal format."""
        try:
            odds_value = int(american_odds)
            
            if odds_value > 0:
                # Positive American odds: (odds/100) + 1
                decimal_odds = (odds_value / 100) + 1
            else:
                # Negative American odds: (100/|odds|) + 1
                decimal_odds = (100 / abs(odds_value)) + 1
            
            return round(decimal_odds, 2)
        except ValueError:
            raise ValueError(f"Invalid American odds format: {american_odds}") 