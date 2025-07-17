#!/usr/bin/env python3
"""
Simple Odds Scanner - Multi-Bookmaker (Web Scraping)
Retrieves moneyline odds from Pinnacle and Codere match pages
"""

from pinnacle_api import PinnacleAPI
from codere_api import CodereAPI

class OddsScanner:
    """Main scanner application for multiple bookmakers"""
    
    def __init__(self):
        self.pinnacle_api = PinnacleAPI()
        self.codere_api = CodereAPI()
    
    def scan_match_odds(self, pinnacle_url: str = None, codere_url: str = None):
        """Scan odds for a specific match from multiple bookmakers."""
        if not pinnacle_url:
            # Use the example URL provided by the user
            pinnacle_url = "https://www.pinnacle.com/es/soccer/mexico-liga-mx/santos-laguna-vs-deportivo-toluca/1611487196/#all"
            print(f"Using Pinnacle URL: {pinnacle_url}")
        
        if not codere_url:
            # Use the example Codere URL provided by the user
            codere_url = "https://apuestas.codere.mx/es_MX/e/9632383/Santos-Laguna-v-Toluca"
            print(f"Using Codere URL: {codere_url}")
        
        print("\n=== Scanning Match Odds (Multi-Bookmaker) ===")
        
        # Get odds from both bookmakers
        pinnacle_data = self.pinnacle_api.get_match_odds(pinnacle_url)
        codere_data = self.codere_api.get_match_odds(codere_url)
        
        # Display results
        self._display_comparison(pinnacle_data, codere_data)
    
    def _display_comparison(self, pinnacle_data: dict, codere_data: dict):
        """Display odds comparison between bookmakers."""
        print("\n" + "="*60)
        print("ODDS COMPARISON")
        print("="*60)
        
        # Display Pinnacle odds
        if pinnacle_data and pinnacle_data.get('odds'):
            print(f"\n📊 PINNACLE:")
            print(f"   Match: {pinnacle_data.get('teams', 'Unknown')}")
            odds = pinnacle_data.get('odds', [])
            if len(odds) >= 3:
                print(f"   Home: {odds[0]}")
                print(f"   Draw: {odds[1]}")
                print(f"   Away: {odds[2]}")
            else:
                print(f"   Odds: {', '.join(odds)}")
        else:
            print(f"\n📊 PINNACLE: No data available")
        
        # Display Codere odds
        if codere_data and codere_data.get('odds'):
            print(f"\n🎯 CODERE:")
            print(f"   Match: {codere_data.get('teams', 'Unknown')}")
            odds = codere_data.get('odds', [])
            if len(odds) >= 3:
                print(f"   Home: {odds[0]}")
                print(f"   Draw: {odds[1]}")
                print(f"   Away: {odds[2]}")
            else:
                print(f"   Odds: {', '.join(odds)}")
        else:
            print(f"\n🎯 CODERE: No data available")
        
        # Show best odds if both available
        if pinnacle_data and codere_data and pinnacle_data.get('odds') and codere_data.get('odds'):
            self._show_best_odds(pinnacle_data, codere_data)
        else:
            print(f"\n🏆 BEST ODDS: Cannot compare - missing data from one or both bookmakers")
    
    def _show_best_odds(self, pinnacle_data: dict, codere_data: dict):
        """Show the best odds for each outcome."""
        print(f"\n🏆 BEST ODDS:")
        
        pinnacle_odds = pinnacle_data.get('odds', [])
        codere_odds = codere_data.get('odds', [])
        
        if len(pinnacle_odds) >= 3 and len(codere_odds) >= 3:
            outcomes = ['Home', 'Draw', 'Away']
            for i, outcome in enumerate(outcomes):
                pinnacle_odd = float(pinnacle_odds[i]) if pinnacle_odds[i].replace('.', '').isdigit() else 0
                codere_odd = float(codere_odds[i]) if codere_odds[i].replace('.', '').isdigit() else 0
                
                if pinnacle_odd > codere_odd and pinnacle_odd > 0:
                    print(f"   {outcome}: {pinnacle_odd} (Pinnacle)")
                elif codere_odd > 0:
                    print(f"   {outcome}: {codere_odd} (Codere)")
                else:
                    print(f"   {outcome}: N/A")
    
    def scan_custom_match(self):
        """Allow user to input custom match URLs for both bookmakers."""
        print("\n=== Custom Match Scanner ===")
        print("Enter Pinnacle and Codere match URLs to compare odds.")
        
        pinnacle_url = input("\nEnter Pinnacle URL (or press Enter for example): ").strip()
        if not pinnacle_url:
            pinnacle_url = "https://www.pinnacle.com/es/soccer/mexico-liga-mx/santos-laguna-vs-deportivo-toluca/1611487196/#all"
        
        codere_url = input("Enter Codere URL (or press Enter for example): ").strip()
        if not codere_url:
            codere_url = "https://apuestas.codere.mx/es_MX/e/9632383/Santos-Laguna-v-Toluca"
        
        self.scan_match_odds(pinnacle_url, codere_url)
    
    def run(self):
        """Main application loop"""
        print("=== Multi-Bookmaker Odds Scanner ===")
        print("Retrieving moneyline odds from Pinnacle and Codere\n")
        
        while True:
            print("\nOptions:")
            print("1. Scan example match (Santos Laguna vs Deportivo Toluca)")
            print("2. Scan custom match URLs")
            print("3. Exit")
            
            choice = input("\nEnter your choice (1-3): ").strip()
            
            if choice == "1":
                self.scan_match_odds()
            elif choice == "2":
                self.scan_custom_match()
            elif choice == "3":
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Please try again.")

def main():
    scanner = OddsScanner()
    scanner.run()

if __name__ == "__main__":
    main() 