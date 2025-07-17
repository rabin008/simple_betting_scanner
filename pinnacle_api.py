import requests
from bs4 import BeautifulSoup
from typing import List, Dict
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

class PinnacleAPI:
    """Scrapes soccer odds from Pinnacle's specific match pages using Selenium."""
    
    def __init__(self):
        self.driver = None

    def _setup_driver(self):
        """Set up Chrome driver with appropriate options."""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")  # Run in background
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
            
            # Let Selenium automatically manage ChromeDriver
            self.driver = webdriver.Chrome(options=chrome_options)
            return True
        except WebDriverException as e:
            print(f"Failed to set up Chrome driver: {e}")
            print("You may need to install ChromeDriver manually.")
            return False

    def _cleanup_driver(self):
        """Clean up the driver."""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
            self.driver = None

    def get_match_odds(self, match_url: str) -> Dict:
        """Scrape moneyline odds from a specific match URL."""
        if not self._setup_driver():
            print("Could not set up browser driver.")
            return {}
        
        try:
            print(f"Loading match page: {match_url}")
            self.driver.get(match_url)
            
            # Wait for the page to load
            wait = WebDriverWait(self.driver, 15)
            
            # Wait for odds to load - look for moneyline elements
            possible_selectors = [
                '[data-test-id="moneyline"]',
                '[data-test-id="1X2"]',
                '.moneyline',
                '.match-winner',
                '[class*="moneyline"]',
                '[class*="1X2"]',
                '[class*="match-winner"]'
            ]
            
            odds_loaded = False
            for selector in possible_selectors:
                try:
                    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
                    odds_loaded = True
                    print(f"Found odds using selector: {selector}")
                    break
                except TimeoutException:
                    continue
            
            if not odds_loaded:
                # Wait a bit more for any dynamic content
                time.sleep(5)
                print("Could not find standard odds elements. Trying alternative approach...")
            
            # Get the page source after JavaScript has loaded
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, "lxml")
            
            match_data = self._extract_match_odds_from_soup(soup, match_url)
            
            if match_data:
                print(f"Successfully scraped odds for: {match_data.get('teams', 'Unknown')}")
                return match_data
            else:
                print("No odds found in the rendered page.")
                return {}
                
        except Exception as e:
            print(f"Error during Selenium scraping: {e}")
            return {}
        finally:
            self._cleanup_driver()

    def _extract_match_odds_from_soup(self, soup, url: str) -> Dict:
        """Extract match odds from the BeautifulSoup object."""
        try:
            # Extract team names from URL or page
            teams = self._extract_teams_from_url(url)
            if not teams:
                teams = self._extract_teams_from_page(soup)
            
            # Extract moneyline odds
            odds = self._extract_moneyline_odds(soup)
            
            if teams and odds:
                return {
                    "teams": teams,
                    "odds": odds,
                    "url": url
                }
            
        except Exception as e:
            print(f"Error extracting match data: {e}")
        
        return {}

    def _extract_teams_from_url(self, url: str) -> str:
        """Extract team names from the URL."""
        try:
            # Example URL: https://www.pinnacle.com/es/soccer/mexico-liga-mx/santos-laguna-vs-deportivo-toluca/1611487196/#all
            parts = url.split('/')
            for part in parts:
                if 'vs' in part:
                    # Replace hyphens with spaces and capitalize
                    teams = part.replace('-', ' ').replace('_', ' ')
                    return teams.title()
        except Exception:
            pass
        return ""

    def _extract_teams_from_page(self, soup) -> str:
        """Extract team names from the page content."""
        try:
            # Look for team names in various elements
            team_selectors = [
                'h1',
                '[data-test-id="event-title"]',
                '.event-title',
                '.match-title',
                '[class*="title"]'
            ]
            
            for selector in team_selectors:
                elements = soup.select(selector)
                for element in elements:
                    text = element.get_text(strip=True)
                    if ' vs ' in text or ' v ' in text:
                        return text
        except Exception:
            pass
        return ""

    def _extract_moneyline_odds(self, soup) -> List[str]:
        """Extract moneyline odds from the page."""
        odds = []
        
        # Try multiple approaches to find moneyline odds
        approaches = [
            self._extract_by_data_attributes,
            self._extract_by_class_names,
            self._extract_by_text_patterns
        ]
        
        for approach in approaches:
            odds = approach(soup)
            if odds:
                return odds
        
        return []

    def _extract_by_data_attributes(self, soup) -> List[str]:
        """Extract odds using data-test-id attributes."""
        odds = []
        
        # Look for moneyline odds with data attributes
        odds_elements = soup.select('[data-test-id*="moneyline"], [data-test-id*="1X2"], [data-test-id*="selection-price"]')
        
        for element in odds_elements:
            text = element.get_text(strip=True)
            if text and any(char.isdigit() for char in text):
                odds.append(text)
        
        return odds[:3]  # Return first 3 odds (Home, Draw, Away)

    def _extract_by_class_names(self, soup) -> List[str]:
        """Extract odds using common class name patterns."""
        odds = []
        
        # Look for elements with common betting odds class names
        odds_containers = soup.find_all(['div', 'span'], class_=lambda x: x and any(word in x.lower() for word in ['odds', 'price', 'selection', 'moneyline', '1x2']))
        
        for container in odds_containers:
            text = container.get_text(strip=True)
            if text and any(char.isdigit() for char in text) and len(text) < 10:
                odds.append(text)
        
        return odds[:3]

    def _extract_by_text_patterns(self, soup) -> List[str]:
        """Extract odds by looking for number patterns."""
        odds = []
        
        # Find all text that looks like odds (numbers with decimals)
        import re
        all_text = soup.get_text()
        odds_pattern = r'\d+\.\d+'
        found_odds = re.findall(odds_pattern, all_text)
        
        # Filter and return first 3 unique odds
        unique_odds = []
        for odd in found_odds:
            if odd not in unique_odds and len(unique_odds) < 3:
                unique_odds.append(odd)
        
        return unique_odds

    def get_soccer_events(self) -> List[Dict]:
        """Legacy method - now redirects to get_match_odds for specific URLs."""
        print("Please use get_match_odds() with a specific match URL instead.")
        return [] 