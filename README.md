# Sportsbook Scanner

A comprehensive web scraping and analysis tool that retrieves soccer odds from **6 working sportsbooks** and provides advanced betting analysis including arbitrage opportunities. Currently focuses on Leagues Cup matches with real-time odds comparison and profit analysis.

## Features

- **League Scanner**: Scrapes entire Leagues Cup league pages from 6 working sportsbooks
- **Moneyline Odds**: Displays home, draw, and away odds for each match
- **Web Scraping**: Uses Selenium to handle dynamic JavaScript content
- **Multiple Sportsbooks**: Compare odds across 6 different bookmakers
- **Real-time Data**: Scrapes live odds from public websites
- **Data Export**: Saves results to JSON files for analysis
- **Cross-Platform Support**: Works with global, Mexican, and European bookmakers
- **Advanced Analysis**: Team name normalization and odds comparison
- **Arbitrage Detection**: Identifies profitable betting opportunities
- **Margin Analysis**: Calculates bookmaker margins and market efficiency

## Setup

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Install Chrome/Chromium**: The scraper uses Selenium with Chrome WebDriver

3. **Run the league scanner**:
```bash
python league_scanner.py
```

## Usage

### League Scanner (Main Tool)
The primary functionality scrapes entire Leagues Cup leagues from all working sportsbooks:

```bash
python league_scanner.py
```

This will:
- Load Leagues Cup pages from all 6 working sportsbooks
- Display all matches with their moneyline odds
- Show home, draw, and away odds for each match
- Save results to JSON files for analysis

### Data Analysis Pipeline
After scraping, you can run the analysis tools:

```bash
# Clean and normalize odds data
python clean_odds_analyzer.py

# Analyze arbitrage opportunities
python arbitrage_analyzer.py
```

### Individual Match Scanner (Reference)
For scraping specific match URLs (limited to Pinnacle and Codere):

```bash
python scanner.py
```

## Supported Sportsbooks

### Currently Working (6)
- **Pinnacle Sports**: Professional odds, high limits
- **Codere**: Mexican sportsbook, local odds
- **Luckia**: European sportsbook with decimal odds
- **Betfair Exchange**: Exchange platform with back/lay odds
- **Caliente**: Popular Mexican betting platform
- **Novibet**: European platform with American odds conversion

### In Development (3)
- **Bet365**: World's largest sportsbook *(commented out due to sophisticated anti-scraping measures)*
- **PlayDoit**: Mexican sportsbook *(commented out due to iframe-based system)*
- **Betcris**: International sportsbook *(commented out due to authentication requirements)*

## Technical Details

- **Web Scraping**: Selenium WebDriver with Chrome in headless mode
- **HTML Parsing**: BeautifulSoup4 for extracting odds data
- **Browser Automation**: Handles JavaScript-rendered content
- **Error Handling**: Robust error handling for network issues and site changes
- **Anti-Detection**: Advanced techniques to handle sophisticated anti-scraping measures
- **Dynamic Content**: Extended wait times and scroll triggering for lazy-loaded content

## Files

### Core Scraping Tools
- `league_scanner.py` - Main comprehensive league scanning functionality
- `pinnacle_api.py` - Pinnacle Sports scraper
- `codere_api.py` - Codere scraper
- `luckia_api.py` - Luckia scraper
- `betfair_api.py` - Betfair Exchange scraper
- `caliente_api.py` - Caliente scraper
- `novibet_api.py` - Novibet scraper
- `playdoit_api.py` - PlayDoit scraper *(commented out)*
- `bet365_api.py` - Bet365 scraper *(commented out)*
- `betcris_api.py` - Betcris scraper *(commented out)*
- `scanner.py` - Individual match scanner (reference code)
- `save_results.py` - Data export functionality

### Analysis Tools
- `clean_odds_analyzer.py` - Normalizes team names and compares odds across bookmakers
- `arbitrage_analyzer.py` - Identifies arbitrage opportunities and calculates margins

### Data Files
- `liga_mx_odds_20250728_105053.json` - Raw scraped odds data
- `leagues_cup_odds_analysis.json` - Processed and normalized odds analysis
- `arbitrage_analysis.json` - Arbitrage opportunity analysis results

- `requirements.txt` - Python dependencies

## Dependencies

- `selenium` - Web browser automation
- `beautifulsoup4` - HTML parsing
- `lxml` - XML/HTML parser
- `requests` - HTTP requests
- `webdriver-manager` - Automatic ChromeDriver management

## Advanced Features

### Anti-Scraping Countermeasures
- **User Agent Rotation**: Custom user agents to avoid detection
- **Extended Wait Times**: Up to 30 seconds for dynamic content
- **Scroll Triggering**: Activates lazy-loaded content
- **Multiple Selectors**: Fallback CSS selectors for site changes

### Data Management
- **JSON Export**: Automatic saving of scraped data
- **Timestamped Files**: Results saved with timestamps
- **Debug Support**: HTML page sources saved for troubleshooting
- **Error Recovery**: Graceful handling of scraping failures

### Analysis Capabilities
- **Team Name Normalization**: Handles variations across bookmakers
- **Odds Comparison**: Finds best odds for each outcome
- **Arbitrage Detection**: Identifies profitable betting opportunities
- **Margin Analysis**: Calculates bookmaker margins and market efficiency
- **Coverage Analysis**: Tracks how many bookmakers cover each match

## Analysis Pipeline

### 1. Data Collection
```bash
python league_scanner.py
```
Scrapes odds from all 6 working sportsbooks for Leagues Cup matches.

### 2. Data Processing
```bash
python clean_odds_analyzer.py
```
Normalizes team names, compares odds across bookmakers, and identifies best odds.

### 3. Arbitrage Analysis
```bash
python arbitrage_analyzer.py
```
Analyzes margins, identifies arbitrage opportunities, and calculates potential profits.

## Development Status

### Working Bookmakers (6)
All 6 working bookmakers are fully functional and actively scrape Leagues Cup odds.

### Development Challenges
- **Bet365**: Sophisticated anti-scraping measures require advanced techniques
- **PlayDoit**: Iframe-based system needs specialized handling
- **Betcris**: Authentication requirements need to be resolved

## Recent Analysis Results

The latest analysis of Leagues Cup matches shows:
- **18 Matches** analyzed across 6 sportsbooks
- **17 Near-Arbitrage** opportunities (low margin < 5%)
- **0 Actual Arbitrage** opportunities (markets are efficient)
- **Best Margins**: LA vs Mazatlán (1.19%), Toluca vs Columbus (1.75%)
- **Market Efficiency**: Very competitive odds across all bookmakers 