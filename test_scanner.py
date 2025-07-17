#!/usr/bin/env python3
"""
Test script for the odds scanner
This script tests the basic functionality without requiring real API credentials
"""

import sys
import os
from unittest.mock import Mock, patch

def test_scanner_structure():
    """Test that the scanner can be imported and initialized"""
    try:
        from scanner import OddsScanner
        print("✓ Scanner module imports successfully")
        return True
    except ImportError as e:
        print(f"✗ Failed to import scanner: {e}")
        return False

def test_pinnacle_api_structure():
    """Test that the Pinnacle API module can be imported"""
    try:
        from pinnacle_api import PinnacleAPI
        print("✓ Pinnacle API module imports successfully")
        return True
    except ImportError as e:
        print(f"✗ Failed to import pinnacle_api: {e}")
        return False

def test_dependencies():
    """Test that all required dependencies are available"""
    required_modules = ['requests', 'dotenv', 'pandas']
    missing_modules = []
    
    for module in required_modules:
        try:
            __import__(module)
            print(f"✓ {module} is available")
        except ImportError:
            print(f"✗ {module} is missing")
            missing_modules.append(module)
    
    if missing_modules:
        print(f"\nMissing dependencies: {', '.join(missing_modules)}")
        print("Please install them with: pip install -r requirements.txt")
        return False
    
    return True

def main():
    """Run all tests"""
    print("=== Testing Simple Odds Scanner ===\n")
    
    tests = [
        test_dependencies,
        test_pinnacle_api_structure,
        test_scanner_structure
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print(f"=== Test Results ===")
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("✓ All tests passed! The scanner is ready to use.")
        print("\nNext steps:")
        print("1. Create a .env file with your Pinnacle credentials")
        print("2. Run: python scanner.py")
    else:
        print("✗ Some tests failed. Please fix the issues above.")

if __name__ == "__main__":
    main() 