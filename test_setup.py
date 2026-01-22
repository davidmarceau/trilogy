"""
Setup Test Script
Verifies that all components are properly configured before running full analysis
"""

import os
import sys
from dotenv import load_dotenv

def test_environment():
    """Test environment variables"""
    print("Testing Environment Variables...")
    load_dotenv()

    api_key = os.getenv('ANTHROPIC_API_KEY')
    if api_key:
        print("  ✓ ANTHROPIC_API_KEY found")
        if api_key.startswith('sk-ant-'):
            print("  ✓ API key format looks correct")
        else:
            print("  ⚠ Warning: API key format may be incorrect (should start with 'sk-ant-')")
    else:
        print("  ✗ ANTHROPIC_API_KEY not found in .env file")
        return False

    return True

def test_google_credentials():
    """Test Google credentials file"""
    print("\nTesting Google Credentials...")

    if os.path.exists('credentials.json'):
        print("  ✓ credentials.json found")

        # Check if it's valid JSON
        try:
            import json
            with open('credentials.json', 'r') as f:
                creds = json.load(f)

            if 'installed' in creds or 'web' in creds:
                print("  ✓ credentials.json appears to be valid OAuth credentials")
            else:
                print("  ⚠ Warning: credentials.json format may not be correct")
        except Exception as e:
            print(f"  ✗ Error reading credentials.json: {e}")
            return False
    else:
        print("  ✗ credentials.json not found")
        print("    Download from Google Cloud Console and place in project directory")
        return False

    return True

def test_dependencies():
    """Test required Python packages"""
    print("\nTesting Python Dependencies...")

    required_packages = [
        ('google.auth', 'google-auth'),
        ('google.oauth2', 'google-auth-oauthlib'),
        ('googleapiclient', 'google-api-python-client'),
        ('anthropic', 'anthropic'),
        ('pandas', 'pandas'),
        ('dotenv', 'python-dotenv')
    ]

    all_installed = True
    for module_name, package_name in required_packages:
        try:
            __import__(module_name)
            print(f"  ✓ {package_name} installed")
        except ImportError:
            print(f"  ✗ {package_name} not installed")
            all_installed = False

    if not all_installed:
        print("\n  Run: pip install -r requirements.txt")
        return False

    return True

def test_config():
    """Test configuration file"""
    print("\nTesting Configuration...")

    try:
        import config
        print("  ✓ config.py found")

        if hasattr(config, 'SPREADSHEET_ID'):
            if config.SPREADSHEET_ID and len(config.SPREADSHEET_ID) > 20:
                print(f"  ✓ SPREADSHEET_ID configured: {config.SPREADSHEET_ID[:20]}...")
            else:
                print("  ⚠ Warning: SPREADSHEET_ID may not be set correctly")
        else:
            print("  ✗ SPREADSHEET_ID not found in config.py")
            return False

    except ImportError:
        print("  ✗ config.py not found")
        return False

    return True

def test_anthropic_connection():
    """Test connection to Anthropic API"""
    print("\nTesting Anthropic API Connection...")

    load_dotenv()
    api_key = os.getenv('ANTHROPIC_API_KEY')

    if not api_key:
        print("  ✗ Cannot test: API key not found")
        return False

    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)

        # Test with a simple message
        message = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=50,
            messages=[
                {"role": "user", "content": "Say 'API connection successful'"}
            ]
        )

        print("  ✓ Successfully connected to Anthropic API")
        print(f"  ✓ Response: {message.content[0].text}")
        return True

    except Exception as e:
        print(f"  ✗ API connection failed: {str(e)}")
        return False

def test_google_sheets_access():
    """Test Google Sheets access"""
    print("\nTesting Google Sheets Access...")

    if not os.path.exists('credentials.json'):
        print("  ⚠ Skipping: credentials.json not found")
        return False

    try:
        import config
        from google_sheets_client import GoogleSheetsClient

        print("  ℹ Initializing Google Sheets client (may open browser for authentication)...")
        client = GoogleSheetsClient(config.SPREADSHEET_ID)

        print("  ✓ Successfully authenticated with Google")

        # Try to read data
        vendors = client.get_all_vendors()
        print(f"  ✓ Successfully read spreadsheet: {len(vendors)} vendors found")

        return True

    except Exception as e:
        print(f"  ✗ Google Sheets access failed: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("="*80)
    print("VENDOR ANALYSIS APPLICATION - SETUP TEST")
    print("="*80)
    print()

    results = []

    # Run tests
    results.append(("Environment Variables", test_environment()))
    results.append(("Python Dependencies", test_dependencies()))
    results.append(("Google Credentials", test_google_credentials()))
    results.append(("Configuration", test_config()))
    results.append(("Anthropic API", test_anthropic_connection()))
    results.append(("Google Sheets Access", test_google_sheets_access()))

    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}: {test_name}")

    print()
    print(f"Results: {passed}/{total} tests passed")

    if passed == total:
        print("\n✓ All tests passed! You're ready to run the full analysis.")
        print("\nRun: python main.py")
    else:
        print("\n⚠ Some tests failed. Please fix the issues above before running the analysis.")
        print("\nSee README.md or QUICKSTART.md for setup instructions.")

    print()

if __name__ == "__main__":
    main()
