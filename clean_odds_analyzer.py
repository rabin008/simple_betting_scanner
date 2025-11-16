#!/usr/bin/env python3
"""
Clean Odds Analyzer - Focus on Leagues Cup matches with organized output
"""

import json
from collections import defaultdict

def normalize_team_names(teams):
    """Normalize team names to handle variations across bookmakers."""
    normalized = teams.lower()
    
    # Common variations mapping for Leagues Cup teams
    variations = {
        'cf montreal': 'montreal',
        'cf montréal': 'montreal',
        'club león': 'león',
        'club leon': 'león',
        'leon': 'león',
        'deportivo toluca': 'toluca',
        'columbus crew': 'columbus',
        'columbus sc': 'columbus',
        'new york city': 'nyc',
        'new york city fc': 'nyc',
        'club puebla': 'puebla',
        'tigres uanl': 'tigres',
        'houston dynamo': 'houston',
        'houston dynamo fc': 'houston',
        'los angeles fc': 'la fc',
        'los angeles': 'la fc',
        'mazatlán fc': 'mazatlán',
        'mazatlan fc': 'mazatlán',
        'cf pachuca': 'pachuca',
        'san diego fc': 'san diego',
        'inter miami': 'miami',
        'inter miami cf': 'miami',
        'atlas fc': 'atlas',
        'pumas unam': 'pumas',
        'orlando city': 'orlando',
        'orlando city sc': 'orlando',
        'minnesota united': 'minnesota',
        'minnesota united fc': 'minnesota',
        'querétaro fc': 'querétaro',
        'queretaro': 'querétaro',
        'club américa': 'américa',
        'cf américa': 'américa',
        'america': 'américa',
        'real salt lake': 'salt lake',
        'portland timbers': 'portland',
        'atlético san luis': 'atlético san luis',
        'atletico san luis': 'atlético san luis',
        'cf monterrey': 'monterrey',
        'fc cincinnati': 'cincinnati',
        'chivas guadalajara': 'guadalajara',
        'new york red bulls': 'red bulls',
        'colorado rapids': 'colorado',
        'colorado': 'colorado',
        'santos laguna': 'santos laguna',
        'cruz azul': 'cruz azul',
        'seattle sounders': 'seattle',
        'seattle sounders fc': 'seattle',
        'la galaxy': 'la galaxy',
        'los angeles galaxy': 'la galaxy',
        'l.a. galaxy': 'la galaxy',
        'club tijuana': 'tijuana',
        'tijuana xolos de caliente': 'tijuana',
        'tijuana': 'tijuana',
        'club necaxa': 'necaxa',
        'necaxa': 'necaxa',
        'atlanta united': 'atlanta',
        'atlanta united fc': 'atlanta',
        'charlotte fc': 'charlotte',
        'fc juárez': 'juárez',
        'juárez fc': 'juárez',
        'fc juarez': 'juárez'
    }
    
    # First, apply specific variations
    for variation, standard in variations.items():
        if variation in normalized:
            normalized = normalized.replace(variation, standard)
            break
    
    # Then, clean up common suffixes and prefixes that might remain
    # Remove "fc" suffix (case insensitive)
    normalized = normalized.replace(' fc', '').replace(' fc', '')
    # Remove "cf " prefix (case insensitive) 
    normalized = normalized.replace('cf ', '').replace('cf ', '')
    # Remove "club " prefix
    normalized = normalized.replace('club ', '')
    # Remove "deportivo " prefix
    normalized = normalized.replace('deportivo ', '')
    # Remove "inter " prefix
    normalized = normalized.replace('inter ', '')
    # Remove "unam" suffix
    normalized = normalized.replace(' unam', '')
    # Remove "uanl" suffix
    normalized = normalized.replace(' uanl', '')
    # Remove "utd" suffix
    normalized = normalized.replace(' utd', '')
    # Remove "sc" suffix
    normalized = normalized.replace(' sc', '')
    
    # Clean up extra spaces
    normalized = ' '.join(normalized.split())
    
    # Final normalization for accent variations
    # Convert "leon" to "león" for consistency
    normalized = normalized.replace('leon', 'león')
    
    # Additional final normalizations for consistency
    # Ensure "houston dynamo" becomes "houston"
    if 'houston dynamo' in normalized:
        normalized = normalized.replace('houston dynamo', 'houston')
    
    # Ensure "new york red bulls" becomes "red bulls"
    if 'new york red bulls' in normalized:
        normalized = normalized.replace('new york red bulls', 'red bulls')
    
    # Ensure "columbus crew" becomes "columbus"
    if 'columbus crew' in normalized:
        normalized = normalized.replace('columbus crew', 'columbus')
    
    # Ensure "real salt lake" becomes "salt lake"
    if 'real salt lake' in normalized:
        normalized = normalized.replace('real salt lake', 'salt lake')
    
    # Ensure "atlanta united" becomes "atlanta"
    if 'atlanta united' in normalized:
        normalized = normalized.replace('atlanta united', 'atlanta')
    
    # Ensure "tijuana xolos de caliente" becomes "tijuana"
    if 'tijuana xolos de caliente' in normalized:
        normalized = normalized.replace('tijuana xolos de caliente', 'tijuana')
    
    # Ensure "queretaro" becomes "querétaro" for consistency
    if 'queretaro' in normalized:
        normalized = normalized.replace('queretaro', 'querétaro')
    
    # Ensure "atletico san luis" becomes "atlético san luis" for consistency
    if 'atletico san luis' in normalized:
        normalized = normalized.replace('atletico san luis', 'atlético san luis')
    
    # Ensure "juarez" becomes "juárez" for consistency
    if 'juarez' in normalized:
        normalized = normalized.replace('juarez', 'juárez')
    
    # Ensure "los angeles galaxy" becomes "la galaxy" for consistency
    if 'los angeles galaxy' in normalized:
        normalized = normalized.replace('los angeles galaxy', 'la galaxy')
    
    # Ensure "mazatlan" becomes "mazatlán" for consistency
    if 'mazatlan' in normalized:
        normalized = normalized.replace('mazatlan', 'mazatlán')
    
    return normalized

def convert_american_to_decimal(american_odds):
    """Convert American odds to decimal odds."""
    try:
        odds = float(american_odds)
        if odds > 0:
            return (odds / 100) + 1
        else:
            return (100 / abs(odds)) + 1
    except ValueError:
        return None

def is_leagues_cup_match(teams):
    """Check if this is a Leagues Cup match (MLS vs Liga MX)."""
    teams_lower = teams.lower()
    
    # MLS teams (including original variations)
    mls_teams = [
        'columbus', 'nyc', 'new york city', 'houston', 'la fc', 'los angeles fc', 'los angeles', 'san diego', 'miami', 
        'orlando', 'minnesota', 'salt lake', 'portland', 'cincinnati',
        'red bulls', 'colorado', 'seattle', 'la galaxy', 'los angeles galaxy', 'l.a. galaxy', 'atlanta', 
        'charlotte', 'montreal', 'montréal'
    ]
    
    # Liga MX teams (including original variations)
    liga_mx_teams = [
        'león', 'leon', 'toluca', 'puebla', 'tigres', 'mazatlán', 'mazatlan', 'pachuca',
        'atlas', 'pumas', 'querétaro', 'queretaro', 'américa', 'america',
        'atlético san luis', 'atletico san luis', 'monterrey', 'guadalajara', 
        'santos laguna', 'cruz azul', 'tijuana', 'necaxa', 'juárez', 'juarez'
    ]
    
    # Check if match contains both MLS and Liga MX teams
    has_mls = any(team in teams_lower for team in mls_teams)
    has_liga_mx = any(team in teams_lower for team in liga_mx_teams)
    
    return has_mls and has_liga_mx

def extract_matches_from_data(data):
    """Extract Leagues Cup matches from the JSON data."""
    matches = []
    
    for bookmaker, bookmaker_data in data.items():
        if bookmaker == 'metadata':
            continue
            
        for match_data in bookmaker_data['matches']:
            teams = match_data['teams']
            
            # Only include Leagues Cup matches
            if not is_leagues_cup_match(teams):
                continue
                
            normalized_teams = normalize_team_names(teams)
            
            # Handle different odds formats
            if 'decimal_odds' in match_data:
                odds = [float(odd) for odd in match_data['decimal_odds']]
            elif 'american_odds' in match_data:
                odds = [convert_american_to_decimal(odd) for odd in match_data['american_odds']]
                odds = [odd for odd in odds if odd is not None]
            elif 'odds' in match_data:
                odds = [float(odd) for odd in match_data['odds']]
            else:
                continue
            
            if len(odds) >= 3:  # Need 3 outcomes for soccer (Home, Draw, Away)
                match = {
                    'teams': normalized_teams,
                    'original_teams': teams,
                    'bookmaker': bookmaker_data['bookmaker'],
                    'odds': odds
                }
                matches.append(match)
    
    return matches

def group_matches_by_teams(matches):
    """Group matches by normalized team names."""
    grouped = defaultdict(list)
    
    for match in matches:
        grouped[match['teams']].append(match)
    
    return grouped

def find_best_odds_for_each_outcome(matches):
    """Find the best odds for each outcome across all bookmakers."""
    if not matches:
        return []
    
    num_outcomes = len(matches[0]['odds'])
    best_odds = []
    
    for outcome_idx in range(num_outcomes):
        best_odd = 0
        best_bookmaker = ""
        
        for match in matches:
            if outcome_idx < len(match['odds']):
                odd = match['odds'][outcome_idx]
                if odd > best_odd:
                    best_odd = odd
                    best_bookmaker = match['bookmaker']
        
        if best_odd > 0:
            best_odds.append({
                'bookmaker': best_bookmaker,
                'odd': best_odd
            })
    
    return best_odds

def analyze_leagues_cup_odds(json_file):
    """Main analysis function for Leagues Cup matches that returns JSON data."""
    # Load JSON data
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Extract and group Leagues Cup matches
    all_matches = extract_matches_from_data(data)
    grouped_matches = group_matches_by_teams(all_matches)
    
    # Prepare results
    results = {
        'metadata': {
            'source_file': json_file,
            'analysis_date': data['metadata']['scraped_at'],
            'total_bookmakers': data['metadata']['total_bookmakers'],
            'total_matches': data['metadata']['total_matches'],
            'leagues_cup_matches_found': len(grouped_matches),
            'analysis_type': 'leagues_cup_odds_analysis'
        },
        'matches': []
    }
    
    # Sort matches by number of bookmakers (most coverage first)
    sorted_groups = sorted(grouped_matches.items(), 
                          key=lambda x: len(x[1]), reverse=True)
    
    # Analyze each group
    for teams, matches in sorted_groups:
        match_analysis = {
            'teams': teams,
            'coverage': len(matches),
            'all_odds': [],
            'best_odds': {}
        }
        
        # Add all available odds
        for match in matches:
            odds_data = {
                'bookmaker': match['bookmaker'],
                'home': round(match['odds'][0], 3),
                'draw': round(match['odds'][1], 3),
                'away': round(match['odds'][2], 3)
            }
            match_analysis['all_odds'].append(odds_data)
        
        # Find best odds for each outcome
        best_odds = find_best_odds_for_each_outcome(matches)
        
        if len(best_odds) >= 3:
            match_analysis['best_odds'] = {
                'home': {
                    'odd': round(best_odds[0]['odd'], 3),
                    'bookmaker': best_odds[0]['bookmaker']
                },
                'draw': {
                    'odd': round(best_odds[1]['odd'], 3),
                    'bookmaker': best_odds[1]['bookmaker']
                },
                'away': {
                    'odd': round(best_odds[2]['odd'], 3),
                    'bookmaker': best_odds[2]['bookmaker']
                }
            }
        
        results['matches'].append(match_analysis)
    
    return results

def main():
    """Main function."""
    json_file = "liga_mx_odds_20250801_090532.json"
    
    try:
        results = analyze_leagues_cup_odds(json_file)
        
        # Print JSON output
        print(json.dumps(results, indent=2, ensure_ascii=False))
        
        # Also save to file
        output_file = "leagues_cup_odds_analysis.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\nResults saved to: {output_file}")
        
    except Exception as e:
        print(f"Error during analysis: {e}")

if __name__ == "__main__":
    main() 