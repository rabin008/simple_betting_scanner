#!/usr/bin/env python3
"""
Caliente API - Web scraping for Caliente odds
Scrapes league matches from Caliente's sports betting platform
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

class CalienteAPI:
    """Scrapes odds from Caliente's sports betting platform"""
    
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
            print(f"Error setting up Caliente driver: {e}")
            return False
    
    def _cleanup_driver(self):
        """Clean up the Chrome driver."""
        if self.driver:
            try:
                self.driver.quit()
            except Exception as e:
                print(f"Error cleaning up Caliente driver: {e}")
            finally:
                self.driver = None
    
    def get_league_matches(self, url: str) -> List[Dict]:
        """Get all matches from Caliente league page."""
        try:
            print("Scraping Caliente league page...")
            if not self._setup_driver():
                print("Could not set up browser driver for Caliente.")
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
                    '[class*="match"]',
                    '.game',
                    '[class*="game"]'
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
                print("\n=== CALIENTE HTML SNIPPET FOR DEBUGGING ===")
                print("First 2000 characters of page source:")
                print(page_source[:2000])
                print("\n=== END HTML SNIPPET ===\n")
                
                # Save full page source to file for manual inspection
                with open("caliente_page_source.html", "w", encoding="utf-8") as f:
                    f.write(page_source)
                print("Full page source saved to 'caliente_page_source.html' for manual inspection")
                
                soup = BeautifulSoup(page_source, "lxml")
                matches = self._extract_matches_from_soup(soup)
                
                if matches:
                    print(f"Successfully scraped {len(matches)} matches from Caliente!")
                    return matches
                else:
                    print("No matches found in the rendered page.")
                    return []
                    
            finally:
                self._cleanup_driver()
                
        except Exception as e:
            print(f"Error scraping Caliente league: {e}")
            return []
    
    def _extract_matches_from_soup(self, soup) -> List[Dict]:
        """Extract matches from Caliente league page."""
        matches = []
        
        # Look for match rows - Caliente uses tr.mkt.mkt_content for each match
        match_rows = soup.select('tr.mkt.mkt_content')
        print(f"Found {len(match_rows)} potential match rows")
        
        for row in match_rows:
            try:
                # Extract team names from seln-name spans
                team_elements = row.select('span.seln-name')
                if len(team_elements) < 2:
                    continue
                
                team1 = team_elements[0].get_text(strip=True)
                team2 = team_elements[1].get_text(strip=True)
                teams = f"{team1} vs {team2}"
                
                # Extract decimal odds from price.dec spans
                odds_elements = row.select('span.price.dec')
                odds = [elem.get_text(strip=True) for elem in odds_elements if elem.get_text(strip=True)]
                
                print(f"Match: {teams} | Odds found: {odds}")
                
                # For now, if we can't find odds, we'll still include the match with empty odds
                # This allows us to see the team names and verify the scraper is working
                if teams:
                    matches.append({
                        "teams": teams,
                        "odds": odds[:3] if len(odds) >= 3 else ["N/A", "N/A", "N/A"]  # Home, Draw, Away
                    })
                    
            except Exception as e:
                print(f"Error extracting Caliente match: {e}")
                continue
                
        return matches 