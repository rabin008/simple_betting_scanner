#!/usr/bin/env python3
"""
Codere API - Web Scraper for Codere Sports Betting
Scrapes odds from Codere's public website using Selenium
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

class CodereAPI:
    """Scrapes odds from Codere's public website"""
    
    def __init__(self):
        self.driver = None
        self.base_url = "https://apuestas.codere.mx"
    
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
        """Get all matches from a Codere league page."""
        try:
            print("Scraping Codere league page...")
            if not self._setup_driver():
                print("Could not set up browser driver for Codere.")
                return []
            
            try:
                self.driver.get(url)
                wait = WebDriverWait(self.driver, 15)
                
                # Wait for the page to load
                time.sleep(5)
                
                # Print HTML snippet for debugging
                page_source = self.driver.page_source
                print("\n=== CODERE HTML SNIPPET FOR DEBUGGING ===")
                print("First 2000 characters of page source:")
                print(page_source[:2000])
                print("\n=== END CODERE HTML SNIPPET ===\n")
                
                # Save full page source to file for manual inspection
                with open("codere_page_source.html", "w", encoding="utf-8") as f:
                    f.write(page_source)
                print("Full Codere page source saved to 'codere_page_source.html' for manual inspection")
                
                soup = BeautifulSoup(page_source, "lxml")
                matches = self._extract_matches_from_soup(soup)
                
                if matches:
                    print(f"Successfully scraped {len(matches)} matches from Codere!")
                    return matches
                else:
                    print("No matches found in the rendered page.")
                    return []
                    
            finally:
                self._cleanup_driver()
                
        except Exception as e:
            print(f"Error scraping Codere league: {e}")
            return []
    
    def _extract_matches_from_soup(self, soup) -> list:
        """Extract matches from Codere league page."""
        matches = []
        # Each match is a <tr class="mkt mkt_content ...">
        for row in soup.select('tr.mkt.mkt_content'):
            try:
                seln_tds = row.select('td.seln')
                if len(seln_tds) < 3:
                    continue
                # Home team
                home_td = seln_tds[0]
                home_name_elem = home_td.select_one('.seln-name')
                home_odds_elem = home_td.select_one('.price.dec')
                # Draw
                draw_td = seln_tds[1]
                draw_odds_elem = draw_td.select_one('.price.dec')
                # Away team
                away_td = seln_tds[2]
                away_name_elem = away_td.select_one('.seln-name')
                away_odds_elem = away_td.select_one('.price.dec')
                if not (home_name_elem and home_odds_elem and draw_odds_elem and away_name_elem and away_odds_elem):
                    continue
                teams = f"{home_name_elem.get_text(strip=True)} vs {away_name_elem.get_text(strip=True)}"
                odds = [home_odds_elem.get_text(strip=True), draw_odds_elem.get_text(strip=True), away_odds_elem.get_text(strip=True)]
                print(f"Match: {teams} | Odds: {odds}")
                matches.append({
                    "teams": teams,
                    "odds": odds
                })
            except Exception as e:
                print(f"Error extracting Codere match: {e}")
                continue
        return matches 