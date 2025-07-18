#!/usr/bin/env python3
"""
Betfair API - Web scraping for Betfair odds
Scrapes league matches from Betfair's exchange platform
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

class BetfairAPI:
    """Scrapes odds from Betfair's exchange platform"""
    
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
            print(f"Error setting up Betfair driver: {e}")
            return False
    
    def _cleanup_driver(self):
        """Clean up the Chrome driver."""
        if self.driver:
            try:
                self.driver.quit()
            except Exception as e:
                print(f"Error cleaning up Betfair driver: {e}")
            finally:
                self.driver = None
    
    def get_league_matches(self, url: str) -> List[Dict]:
        """Get all matches from Betfair league page."""
        try:
            print("Scraping Betfair league page...")
            if not self._setup_driver():
                print("Could not set up browser driver for Betfair.")
                return []
            
            try:
                self.driver.get(url)
                wait = WebDriverWait(self.driver, 15)
                
                # Wait for matches to load
                possible_selectors = [
                    '[data-testid="event"]',
                    '.event',
                    '.match',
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
                page_source = self.driver.page_source
                print("\n=== BETFAIR HTML SNIPPET FOR DEBUGGING ===")
                print("First 2000 characters of page source:")
                print(page_source[:2000])
                print("\n=== END HTML SNIPPET ===\n")
                
                # Save full page source to file for manual inspection
                with open("betfair_page_source.html", "w", encoding="utf-8") as f:
                    f.write(page_source)
                print("Full page source saved to 'betfair_page_source.html' for manual inspection")
                
                soup = BeautifulSoup(page_source, "lxml")
                matches = self._extract_matches_from_soup(soup)
                
                if matches:
                    print(f"Successfully scraped {len(matches)} matches from Betfair!")
                    return matches
                else:
                    print("No matches found in the rendered page.")
                    return []
                    
            finally:
                self._cleanup_driver()
                
        except Exception as e:
            print(f"Error scraping Betfair league: {e}")
            return []
    
    def _extract_matches_from_soup(self, soup) -> List[Dict]:
        """Extract matches from Betfair league page."""
        matches = []
        
        # Look for table rows that contain matches
        match_rows = soup.select('tr[ng-repeat-start]')
        print(f"Found {len(match_rows)} potential match rows")
        
        for row in match_rows:
            try:
                # Extract team names from the first td (event-line section)
                team_elements = row.select('td:first-child ul.runners li.name')
                if len(team_elements) < 2:
                    continue
                
                team1 = team_elements[0].get_text(strip=True)
                team2 = team_elements[1].get_text(strip=True)
                teams = f"{team1} vs {team2}"
                
                # Extract odds from the coupon-runners td
                odds_elements = row.select('td.coupon-runners label.Zs3u5.AUP11.Qe-26')
                all_odds = [elem.get_text(strip=True) for elem in odds_elements if elem.get_text(strip=True)]
                
                # Betfair shows back and lay odds alternately: back1, lay1, back2, lay2, back3, lay3
                # We only want the back odds (first, third, fifth)
                back_odds = []
                for i in range(0, len(all_odds), 2):  # Take every other odd (back odds)
                    if i < len(all_odds):
                        back_odds.append(all_odds[i])
                
                print(f"Match: {teams} | All odds: {all_odds} | Back odds: {back_odds}")
                
                # For now, if we can't find odds, we'll still include the match with empty odds
                # This allows us to see the team names and verify the scraper is working
                if teams:
                    matches.append({
                        "teams": teams,
                        "odds": back_odds[:3] if len(back_odds) >= 3 else ["N/A", "N/A", "N/A"]  # Home, Draw, Away
                    })
                    
            except Exception as e:
                print(f"Error extracting Betfair match: {e}")
                continue
                
        return matches 