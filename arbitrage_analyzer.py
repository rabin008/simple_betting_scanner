#!/usr/bin/env python3
"""
Arbitrage Analyzer - Analyze best odds from each game to identify arbitrage opportunities
"""

import json
from typing import Dict, List, Tuple

def calculate_implied_probabilities(odds: List[float]) -> List[float]:
    """Calculate implied probabilities from decimal odds."""
    return [1 / odd for odd in odds]

def calculate_total_implied_probability(odds: List[float]) -> float:
    """Calculate total implied probability (sum of all outcomes)."""
    return sum(calculate_implied_probabilities(odds))

def calculate_margin(total_probability: float) -> float:
    """Calculate bookmaker margin as a percentage."""
    return (total_probability - 1.0) * 100

def calculate_arbitrage_profit(total_probability: float, stake: float = 100) -> float:
    """Calculate potential arbitrage profit for a given stake."""
    if total_probability < 1.0:
        return (1.0 - total_probability) * stake
    return 0.0

def analyze_arbitrage_opportunities(json_file: str) -> Dict:
    """Analyze arbitrage opportunities from the best odds in each game."""
    
    # Load the analysis data
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    results = {
        'metadata': {
            'source_file': json_file,
            'analysis_type': 'arbitrage_analysis',
            'total_matches': len(data['matches'])
        },
        'arbitrage_opportunities': [],
        'near_arbitrage_opportunities': [],
        'summary': {}
    }
    
    arbitrage_count = 0
    near_arbitrage_count = 0
    
    for match in data['matches']:
        teams = match['teams']
        coverage = match['coverage']
        
        # Only analyze matches with best odds available
        if 'best_odds' not in match or not match['best_odds']:
            continue
        
        # Extract best odds for each outcome
        best_odds = []
        if 'home' in match['best_odds'] and 'draw' in match['best_odds'] and 'away' in match['best_odds']:
            best_odds = [
                match['best_odds']['home']['odd'],
                match['best_odds']['draw']['odd'],
                match['best_odds']['away']['odd']
            ]
        elif 'team1' in match['best_odds'] and 'team2' in match['best_odds']:
            best_odds = [
                match['best_odds']['team1']['odd'],
                match['best_odds']['team2']['odd']
            ]
        
        if not best_odds:
            continue
        
        # Calculate arbitrage metrics
        total_probability = calculate_total_implied_probability(best_odds)
        margin = calculate_margin(total_probability)
        arbitrage_profit = calculate_arbitrage_profit(total_probability)
        
        # Create match analysis
        match_analysis = {
            'teams': teams,
            'coverage': coverage,
            'best_odds': match['best_odds'],
            'total_implied_probability': round(total_probability, 4),
            'margin_percentage': round(margin, 2),
            'arbitrage_profit_per_100': round(arbitrage_profit, 2),
            'is_arbitrage': total_probability < 1.0,
            'is_near_arbitrage': 1.0 <= total_probability < 1.05
        }
        
        # Categorize the opportunity
        if total_probability < 1.0:
            results['arbitrage_opportunities'].append(match_analysis)
            arbitrage_count += 1
        elif total_probability < 1.05:
            results['near_arbitrage_opportunities'].append(match_analysis)
            near_arbitrage_count += 1
    
    # Sort opportunities by profit potential (highest first)
    results['arbitrage_opportunities'].sort(key=lambda x: x['arbitrage_profit_per_100'], reverse=True)
    results['near_arbitrage_opportunities'].sort(key=lambda x: x['margin_percentage'])
    
    # Add summary statistics
    results['summary'] = {
        'total_matches_analyzed': len(data['matches']),
        'arbitrage_opportunities': arbitrage_count,
        'near_arbitrage_opportunities': near_arbitrage_count,
        'total_opportunities': arbitrage_count + near_arbitrage_count
    }
    
    return results

def print_arbitrage_analysis(results: Dict):
    """Print a formatted analysis of arbitrage opportunities."""
    
    print("="*80)
    print("ARBITRAGE OPPORTUNITY ANALYSIS")
    print("="*80)
    print(f"Source: {results['metadata']['source_file']}")
    print(f"Total matches analyzed: {results['summary']['total_matches_analyzed']}")
    print(f"Arbitrage opportunities: {results['summary']['arbitrage_opportunities']}")
    print(f"Near arbitrage opportunities: {results['summary']['near_arbitrage_opportunities']}")
    print(f"Total opportunities: {results['summary']['total_opportunities']}")
    print()
    
    # Print actual arbitrage opportunities
    if results['arbitrage_opportunities']:
        print("🎯 ACTUAL ARBITRAGE OPPORTUNITIES:")
        print("-" * 60)
        for i, opp in enumerate(results['arbitrage_opportunities'], 1):
            print(f"{i}. {opp['teams'].upper()}")
            print(f"   Coverage: {opp['coverage']} bookmakers")
            print(f"   Total Probability: {opp['total_implied_probability']}")
            print(f"   Margin: {opp['margin_percentage']}%")
            print(f"   Profit per $100: ${opp['arbitrage_profit_per_100']}")
            
            # Show best odds
            if 'home' in opp['best_odds']:
                print(f"   Best Home: {opp['best_odds']['home']['odd']} ({opp['best_odds']['home']['bookmaker']})")
                print(f"   Best Draw: {opp['best_odds']['draw']['odd']} ({opp['best_odds']['draw']['bookmaker']})")
                print(f"   Best Away: {opp['best_odds']['away']['odd']} ({opp['best_odds']['away']['bookmaker']})")
            else:
                for key, value in opp['best_odds'].items():
                    print(f"   Best {key}: {value['odd']} ({value['bookmaker']})")
            print()
    else:
        print("❌ NO ACTUAL ARBITRAGE OPPORTUNITIES FOUND")
        print()
    
    # Print near arbitrage opportunities
    if results['near_arbitrage_opportunities']:
        print("🔍 NEAR ARBITRAGE OPPORTUNITIES (Low Margin):")
        print("-" * 60)
        for i, opp in enumerate(results['near_arbitrage_opportunities'], 1):
            print(f"{i}. {opp['teams'].upper()}")
            print(f"   Coverage: {opp['coverage']} bookmakers")
            print(f"   Total Probability: {opp['total_implied_probability']}")
            print(f"   Margin: {opp['margin_percentage']}%")
            
            # Show best odds
            if 'home' in opp['best_odds']:
                print(f"   Best Home: {opp['best_odds']['home']['odd']} ({opp['best_odds']['home']['bookmaker']})")
                print(f"   Best Draw: {opp['best_odds']['draw']['odd']} ({opp['best_odds']['draw']['bookmaker']})")
                print(f"   Best Away: {opp['best_odds']['away']['odd']} ({opp['best_odds']['away']['bookmaker']})")
            else:
                for key, value in opp['best_odds'].items():
                    print(f"   Best {key}: {value['odd']} ({value['bookmaker']})")
            print()
    else:
        print("❌ NO NEAR ARBITRAGE OPPORTUNITIES FOUND")
        print()
    
    # Print summary of all matches by margin
    print("📊 ALL MATCHES BY MARGIN (Lowest to Highest):")
    print("-" * 60)
    
    all_matches = results['arbitrage_opportunities'] + results['near_arbitrage_opportunities']
    all_matches.sort(key=lambda x: x['margin_percentage'])
    
    for i, match in enumerate(all_matches, 1):
        status = "🎯" if match['is_arbitrage'] else "🔍"
        print(f"{i:2d}. {status} {match['teams']} - Margin: {match['margin_percentage']}%")

def main():
    """Main function to run the arbitrage analysis."""
    json_file = "leagues_cup_odds_analysis.json"
    
    try:
        print("Analyzing arbitrage opportunities...")
        results = analyze_arbitrage_opportunities(json_file)
        
        # Print the analysis
        print_arbitrage_analysis(results)
        
        # Save results to JSON file
        output_file = "arbitrage_analysis.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\nResults saved to: {output_file}")
        
    except Exception as e:
        print(f"Error during arbitrage analysis: {e}")

if __name__ == "__main__":
    main() 