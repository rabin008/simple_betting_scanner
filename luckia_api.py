#!/usr/bin/env python3
"""
Luckia API - Web Scraper for Luckia Sports Betting
Scrapes odds from Luckia's public website using Selenium
"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time
import re

class LuckiaAPI:
    """Scrapes odds from Luckia's public website"""
    
    def __init__(self):
        self.driver = None
        self.base_url = "https://www.luckia.mx"
    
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
            print(f"Error setting up Chrome driver: {e}")
            return False
    
    def _cleanup_driver(self):
        """Clean up the Chrome driver."""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
            self.driver = None
    
    def get_league_matches(self, url: str) -> list:
        """Get all matches from a Luckia league page."""
        try:
            print("Scraping Luckia league page...")
            if not self._setup_driver():
                print("Could not set up browser driver for Luckia.")
                return []
            
            try:
                self.driver.get(url)
                wait = WebDriverWait(self.driver, 15)
                
                # Wait for the page to load
                time.sleep(5)
                
                # Print HTML snippet for debugging
                page_source = self.driver.page_source
                print("\n=== LUCKIA HTML SNIPPET FOR DEBUGGING ===")
                print("First 2000 characters of page source:")
                print(page_source[:2000])
                print("\n=== END LUCKIA HTML SNIPPET ===\n")
                
                # Save full page source to file for manual inspection
                with open("luckia_page_source.html", "w", encoding="utf-8") as f:
                    f.write(page_source)
                print("Full Luckia page source saved to 'luckia_page_source.html' for manual inspection")
                
                soup = BeautifulSoup(page_source, "lxml")
                matches = self._extract_matches_from_soup(soup)
                
                if matches:
                    print(f"Successfully scraped {len(matches)} matches from Luckia!")
                    return matches
                else:
                    print("No matches found in the rendered page.")
                    return []
                    
            finally:
                self._cleanup_driver()
                
        except Exception as e:
            print(f"Error scraping Luckia league: {e}")
            return []
    
    def _american_to_decimal(self, american_odds: str) -> float:
        """Convert American odds to decimal format."""
        try:
            odds = int(american_odds)
            if odds > 0:
                # Positive odds: (odds/100) + 1
                return round((odds / 100) + 1, 3)
            else:
                # Negative odds: (100/|odds|) + 1
                return round((100 / abs(odds)) + 1, 3)
        except (ValueError, ZeroDivisionError):
            return 0.0
    
    def _extract_matches_from_soup(self, soup) -> list:
        """Extract matches from Luckia league page."""
        matches = []
        
        # Find all match containers
        match_containers = soup.select('div.lp-event.event-layout')
        print(f"Found {len(match_containers)} match containers")
        
        for container in match_containers:
            try:
                # Extract team names
                team_elements = container.select('span.lp-event__team-name-text')
                if len(team_elements) < 2:
                    continue
                
                home_team = team_elements[0].get_text(strip=True)
                away_team = team_elements[1].get_text(strip=True)
                teams = f"{home_team} vs {away_team}"
                
                # Extract odds from the main 1X2 market only (bettypeid="3000100100000")
                main_market = container.select_one('div.lp-event__picks-group[data-bettypeid="3000100100000"]')
                if not main_market:
                    print(f"Match: {teams} | No main 1X2 market found")
                    continue
                
                odds_elements = main_market.select('div.lp-event__pick[data-pick="1"], div.lp-event__pick[data-pick="X"], div.lp-event__pick[data-pick="2"]')
                american_odds = []
                
                for elem in odds_elements:
                    pick_content = elem.select_one('span.lp-event__pick-content')
                    if pick_content:
                        american_odds.append(pick_content.get_text(strip=True))
                
                # Ensure we have exactly 3 odds (Home, Draw, Away)
                if len(american_odds) == 3:
                    # Convert American odds to decimal
                    decimal_odds = [self._american_to_decimal(odds) for odds in american_odds]
                    
                    print(f"Match: {teams}")
                    print(f"  American: {american_odds}")
                    print(f"  Decimal: {decimal_odds}")
                    
                    matches.append({
                        "teams": teams,
                        "american_odds": american_odds,
                        "decimal_odds": decimal_odds
                    })
                else:
                    print(f"Match: {teams} | Found {len(american_odds)} odds instead of 3")
                    
            except Exception as e:
                print(f"Error extracting Luckia match: {e}")
                continue
                
        return matches 