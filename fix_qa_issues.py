#!/usr/bin/env python3
"""
Fix QA Issues Script
Corrects the errors found during QA review:
1. Complete analysis for 11 vendors missing descriptions/recommendations
2. Fix miscategorized vendors (Salesforce, BDO, Kimble)
3. Search for AWS
"""

import os
from anthropic import Anthropic
from google_sheets_client import GoogleSheetsClient
from config import SPREADSHEET_ID, AI_MODEL, DEPARTMENT_CATEGORIES
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize clients
anthropic_client = Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
sheets_client = GoogleSheetsClient(SPREADSHEET_ID)

print("="*80)
print("FIXING QA ISSUES")
print("="*80)

# Issue 1: Get the 11 incomplete vendors
print("\n[1/4] Reading vendors with missing data...")
incomplete_rows = [30, 93, 109, 129, 147, 176, 207, 233, 267, 300, 321]
all_data = sheets_client.read_range('Vendor Analysis Assessment!A1:E400')

incomplete_vendors = []
for row_num in incomplete_rows:
    row_index = row_num - 1  # Convert to 0-based index
    if row_index < len(all_data):
        row = all_data[row_index]
        if len(row) >= 3:
            vendor_name = row[0]
            department = row[1] if len(row) > 1 else ""
            spend_str = row[2] if len(row) > 2 else "$0"
            incomplete_vendors.append({
                'row': row_num,
                'name': vendor_name,
                'department': department,
                'spend': spend_str
            })

print(f"Found {len(incomplete_vendors)} vendors to analyze")

# Analyze incomplete vendors
print("\n[2/4] Analyzing incomplete vendors with AI...")
fixes = []

for vendor in incomplete_vendors:
    prompt = f"""Analyze this vendor and provide:
1. A concise one-line description (5-10 words) of what they do
2. A recommendation: Terminate, Consolidate, or Optimize

Vendor: {vendor['name']}
Current Department: {vendor['department']}
Annual Spend: {vendor['spend']}

Provide your response in this exact format:
DESCRIPTION: [one-line description]
RECOMMENDATION: [Terminate/Consolidate/Optimize]
"""

    try:
        response = anthropic_client.messages.create(
            model=AI_MODEL,
            max_tokens=200,
            messages=[{"role": "user", "content": prompt}]
        )

        result = response.content[0].text

        # Parse response
        description = ""
        recommendation = ""
        for line in result.split('\n'):
            if line.startswith('DESCRIPTION:'):
                description = line.replace('DESCRIPTION:', '').strip()
            elif line.startswith('RECOMMENDATION:'):
                recommendation = line.replace('RECOMMENDATION:', '').strip()

        fixes.append({
            'row': vendor['row'],
            'name': vendor['name'],
            'description': description,
            'recommendation': recommendation
        })

        print(f"  [OK] Row {vendor['row']}: {vendor['name'][:40]}")

    except Exception as e:
        print(f"  [ERROR] Row {vendor['row']}: {e}")

# Issue 2: Fix miscategorizations
print("\n[3/4] Fixing miscategorized vendors...")
recategorizations = [
    {'name': 'Salesforce Uk Ltd-Uk', 'old_dept': 'Sales', 'new_dept': 'SaaS'},
    {'name': 'Bdo Llp', 'old_dept': 'Finance', 'new_dept': 'Professional Services'},
    {'name': 'Kimble Applications Ltd', 'old_dept': 'Professional Services', 'new_dept': 'SaaS'}
]

dept_fixes = []
for recat in recategorizations:
    for i, row in enumerate(all_data, start=1):
        if row and len(row) > 1 and recat['name'].lower() in row[0].lower():
            dept_fixes.append({
                'row': i,
                'column': 'B',
                'name': row[0],
                'new_value': recat['new_dept']
            })
            print(f"  [OK] Row {i}: {row[0]} -> {recat['new_dept']}")
            break

# Issue 3: Search for AWS
print("\n[4/4] Searching for AWS...")
aws_found = False
for i, row in enumerate(all_data, start=1):
    if row and 'aws' in row[0].lower() or 'amazon web services' in row[0].lower():
        print(f"  [FOUND] Row {i}: {row[0]}")
        if len(row) > 1:
            print(f"    Department: {row[1]}")
        if len(row) > 2:
            print(f"    Spend: {row[2]}")
        aws_found = True

if not aws_found:
    print("  [NOT FOUND] AWS not in the spreadsheet")

# Write fixes to Google Sheets
print("\n" + "="*80)
print("WRITING FIXES TO GOOGLE SHEETS")
print("="*80)

# Write descriptions and recommendations for incomplete vendors
if fixes:
    print(f"\nWriting {len(fixes)} vendor analyses...")
    batch_data = []
    for fix in fixes:
        # Column D (Description)
        batch_data.append({
            'range': f"Vendor Analysis Assessment!D{fix['row']}",
            'values': [[fix['description']]]
        })
        # Column E (Recommendation)
        batch_data.append({
            'range': f"Vendor Analysis Assessment!E{fix['row']}",
            'values': [[fix['recommendation']]]
        })

    sheets_client.batch_update(batch_data)
    print(f"[OK] Updated {len(fixes)} vendors")

# Write department fixes
if dept_fixes:
    print(f"\nWriting {len(dept_fixes)} department corrections...")
    batch_data = []
    for fix in dept_fixes:
        batch_data.append({
            'range': f"Vendor Analysis Assessment!B{fix['row']}",
            'values': [[fix['new_value']]]
        })

    sheets_client.batch_update(batch_data)
    print(f"[OK] Updated {len(dept_fixes)} departments")

print("\n" + "="*80)
print("QA FIXES COMPLETE")
print("="*80)
print("\nSummary:")
print(f"  - Completed analysis for {len(fixes)} vendors")
print(f"  - Fixed {len(dept_fixes)} department categorizations")
print(f"  - AWS search: {'Found' if aws_found else 'Not found'}")
print("\nAll fixes have been written to the Google Sheet.")
