# Simple Odds Scanner

A simple scanner to retrieve odds from multiple bookmakers. Currently supports Pinnacle Sports.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create a `.env` file with your Pinnacle API credentials:
```
PINNACLE_USERNAME=your_username
PINNACLE_PASSWORD=your_password
```

3. Run the scanner:
```bash
python scanner.py
```

## Features

- Retrieve odds from Pinnacle Sports API
- Search for specific events and games
- Display odds in a readable format
- Support for multiple bookmakers (planned)

## Usage

The scanner will prompt you to enter:
1. Sport type (e.g., "soccer", "basketball")
2. Event name or keywords
3. Game/market type (e.g., "moneyline", "spread", "totals")

## Note

You'll need a Pinnacle Sports account and API access to use this scanner. 