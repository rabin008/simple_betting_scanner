#!/usr/bin/env python3
"""
Betcris API - Web scraping for Betcris odds
Scrapes league matches from Betcris's sports betting platform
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

class BetcrisAPI:
    """Scrapes odds from Betcris's sports betting platform"""
    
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
            print(f"Error setting up Betcris driver: {e}")
            return False
    
    def _cleanup_driver(self):
        """Clean up the Chrome driver."""
        if self.driver:
            try:
                self.driver.quit()
            except Exception as e:
                print(f"Error cleaning up Betcris driver: {e}")
            finally:
                self.driver = None
    
    def get_league_matches(self, url: str) -> List[Dict]:
        """Get league matches from Betcris."""
        try:
            self._setup_driver()
            print(f"Loading Betcris page: {url}")
            
            # Try different URL structures
            urls_to_try = [
                url,
                "https://be.betcris.mx/es/apuestas-deportivas/futbol/mexico/liga-mx/",
                "https://be.betcris.mx/es/apuestas-deportivas/futbol/mexico/",
                "https://be.betcris.mx/es/apuestas-deportivas/"
            ]
            
            for i, try_url in enumerate(urls_to_try):
                print(f"Trying URL {i+1}: {try_url}")
                self.driver.get(try_url)
                
                # Wait for dynamic content to load
                print("Waiting for page to load...")
                time.sleep(15)  # Wait 15 seconds for dynamic content
                
                # Check current URL to see if we're still on betslip
                current_url = self.driver.current_url
                print(f"Current URL: {current_url}")
                
                # Wait for specific elements to appear
                try:
                    WebDriverWait(self.driver, 20).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, "div.event, .match-row, .game-row, [class*='event'], [class*='match'], [class*='game'], .bet-event, .bet-match, .sport-event"))
                    )
                    print("Page loaded successfully")
                    
                    # Get page source after waiting
                    page_source = self.driver.page_source
                    print(f"Page source length: {len(page_source)}")
                    
                    # Check if we have actual content (not just betslip)
                    if "betslip" not in page_source.lower() or len(page_source) > 50000:
                        # Save page source for debugging
                        with open(f"betcris_page_source_{i}.html", "w", encoding="utf-8") as f:
                            f.write(page_source)
                        print(f"Saved page source to betcris_page_source_{i}.html")
                        
                        # Print a snippet of the HTML
                        print(f"HTML snippet: {page_source[:2000]}")
                        
                        soup = BeautifulSoup(page_source, 'html.parser')
                        matches = self._extract_matches_from_soup(soup)
                        
                        if matches:
                            print(f"Found {len(matches)} matches with URL {i+1}")
                            return matches
                        else:
                            print(f"No matches found with URL {i+1}, trying next...")
                    else:
                        print(f"Still on betslip page with URL {i+1}, trying next...")
                        
                except TimeoutException:
                    print(f"Timeout waiting for page elements with URL {i+1}")
                    continue
            
            print("All URLs tried, no matches found")
            return []
            
        except Exception as e:
            print(f"Error getting Betcris league matches: {e}")
            return []
        finally:
            self._cleanup_driver()
    
    def _extract_matches_from_soup(self, soup) -> List[Dict]:
        """Extract matches from Betcris league page."""
        matches = []
        
        # Look for match containers - try multiple selectors for Betcris
        match_containers = soup.select('div.event, .bet-event, .bet-match, [class*="event"], [class*="match"], [class*="game"], .event-row, .match-row')
        print(f"Found {len(match_containers)} potential match containers")
        
        for container in match_containers:
            try:
                # Extract team names - try multiple selectors for Betcris
                team_selectors = [
                    'span.team-name',
                    '.team',
                    '.participant',
                    '[class*="team"]',
                    '[class*="participant"]',
                    'div[class*="home"]',
                    'div[class*="away"]',
                    '.event-team',
                    '.match-team'
                ]
                
                team1 = None
                team2 = None
                
                for selector in team_selectors:
                    team_elements = container.select(selector)
                    if len(team_elements) >= 2:
                        team1 = team_elements[0].get_text(strip=True)
                        team2 = team_elements[1].get_text(strip=True)
                        break
                
                if not team1 or not team2:
                    continue
                
                # Look for odds - try multiple selectors for Betcris
                odds_selectors = [
                    'span.odds',
                    '.odds',
                    '.price',
                    '.bet-odds',
                    '[class*="odds"]',
                    '[class*="price"]',
                    'div[class*="bet"]',
                    '.event-odds',
                    '.match-odds'
                ]
                
                odds = []
                for selector in odds_selectors:
                    odds_elements = container.select(selector)
                    for elem in odds_elements:
                        odds_text = elem.get_text(strip=True)
                        if odds_text and odds_text.replace('.', '').replace(',', '').replace('-', '').replace('+', '').isdigit():
                            odds.append(odds_text)
                    if odds:
                        break
                
                print(f"Found {len(odds)} odds for {team1} vs {team2}: {odds}")
                
                # If we found odds, create the match
                if odds:
                    match = {
                        'teams': f"{team1} vs {team2}",
                        'team1': team1,
                        'team2': team2,
                        'odds': odds,
                        'bookmaker': 'Betcris'
                    }
                    matches.append(match)
                    print(f"Extracted match: {team1} vs {team2}")
                    print(f"  Odds: {odds}")
                else:
                    print(f"Could not find odds for: {team1} vs {team2}")
                
            except Exception as e:
                print(f"Error extracting match from container: {e}")
                continue
        
        print(f"Successfully extracted {len(matches)} matches from Betcris")
        return matches 