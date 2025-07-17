# Sportsbook Scanner

A web scraping tool that retrieves soccer odds from multiple sportsbooks. Currently supports **Pinnacle Sports** and **Codere** for Liga MX matches.

## Features

- **League Scanner**: Scrapes entire Liga MX league pages from both Pinnacle and Codere
- **Moneyline Odds**: Displays home, draw, and away odds for each match
- **Web Scraping**: Uses Selenium to handle dynamic JavaScript content
- **Multiple Sportsbooks**: Compare odds across different bookmakers
- **Real-time Data**: Scrapes live odds from public websites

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

### League Scanner
The main functionality is the league scanner that scrapes entire Liga MX leagues:

```bash
python league_scanner.py
```

This will:
- Load the Liga MX page from Pinnacle Sports
- Load the Liga MX page from Codere
- Display all matches with their moneyline odds
- Show home, draw, and away odds for each match

### Individual Match Scanner
For scraping specific match URLs:

```bash
python scanner.py
```

## Supported Sportsbooks

### Pinnacle Sports
- **URL**: https://www.pinnacle.com/es/soccer/mexico-liga-mx/
- **Features**: Professional odds, high limits
- **Scraping**: Uses Selenium to handle dynamic content

### Codere
- **URL**: https://apuestas.codere.mx/es_MX/t/45349/Liga-MX
- **Features**: Mexican sportsbook, local odds
- **Scraping**: Handles complex HTML structure

## Technical Details

- **Web Scraping**: Selenium WebDriver with Chrome in headless mode
- **HTML Parsing**: BeautifulSoup4 for extracting odds data
- **Browser Automation**: Handles JavaScript-rendered content
- **Error Handling**: Robust error handling for network issues and site changes

## Files

- `league_scanner.py` - Main league scanning functionality
- `pinnacle_api.py` - Pinnacle Sports scraper
- `codere_api.py` - Codere scraper
- `scanner.py` - Individual match scanner
- `requirements.txt` - Python dependencies

## Dependencies

- `selenium` - Web browser automation
- `beautifulsoup4` - HTML parsing
- `lxml` - XML/HTML parser
- `requests` - HTTP requests
- `python-dotenv` - Environment variable management

## Note

This tool scrapes publicly available odds from sportsbook websites. Please respect the terms of service of each sportsbook and use responsibly. 