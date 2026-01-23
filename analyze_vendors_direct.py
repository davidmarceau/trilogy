"""
Direct Vendor Analysis Script
Analyzes vendors without requiring external API credentials
Uses built-in knowledge for categorization and recommendations
"""

import csv
import re
from datetime import datetime
from collections import defaultdict

# Department categories
DEPARTMENTS = [
    "IT/Software", "Marketing", "Sales", "HR/Recruiting", "Finance/Accounting",
    "Legal", "Operations", "Customer Support", "R&D", "Security",
    "Infrastructure/Cloud", "Data/Analytics", "Communications", "Travel",
    "Office/Facilities", "Professional Services", "Other"
]

def parse_spend(spend_str):
    """Parse spend string to float"""
    try:
        clean_str = str(spend_str).replace('$', '').replace(',', '').strip()
        return float(clean_str)
    except (ValueError, AttributeError):
        return 0.0

def categorize_vendor(vendor_name, annual_spend):
    """Categorize vendor based on name and provide analysis"""
    name_lower = vendor_name.lower()
    spend = parse_spend(annual_spend)

    # Vendor categorization logic based on name patterns
    vendor_info = {
        'name': vendor_name,
        'annual_spend': annual_spend,
        'spend_value': spend
    }

    # Categorization patterns
    if any(x in name_lower for x in ['salesforce', 'hubspot', 'crm']):
        vendor_info['department'] = 'Sales'
        vendor_info['description'] = 'CRM and sales automation platform'
        vendor_info['recommendation'] = 'Consolidate' if spend > 100000 else 'Optimize'

    elif any(x in name_lower for x in ['aws', 'amazon web', 'cloud']):
        vendor_info['department'] = 'Infrastructure/Cloud'
        vendor_info['description'] = 'Cloud computing and hosting services'
        vendor_info['recommendation'] = 'Optimize'

    elif any(x in name_lower for x in ['navan', 'tripaction', 'travel']):
        vendor_info['department'] = 'Travel'
        vendor_info['description'] = 'Corporate travel management platform'
        vendor_info['recommendation'] = 'Consolidate' if 'navan' in name_lower else 'Optimize'

    elif any(x in name_lower for x in ['bdo', 'grant thornton', 'pwc', 'pricewaterhouse', 'accountant', 'audit']):
        vendor_info['department'] = 'Finance/Accounting'
        vendor_info['description'] = 'Professional accounting and audit services'
        vendor_info['recommendation'] = 'Optimize'

    elif any(x in name_lower for x in ['wework', 'office', 'properties', 'space', 'facilities']):
        vendor_info['department'] = 'Office/Facilities'
        vendor_info['description'] = 'Office space and facilities management'
        vendor_info['recommendation'] = 'Consolidate' if spend < 50000 else 'Optimize'

    elif any(x in name_lower for x in ['insurance', 'aetna', 'bupa', 'cigna', 'allianz']):
        vendor_info['department'] = 'HR/Recruiting'
        vendor_info['description'] = 'Employee insurance and benefits provider'
        vendor_info['recommendation'] = 'Optimize'

    elif any(x in name_lower for x in ['linkedin', 'recruitment', 'recruiting', 'hr solution']):
        vendor_info['department'] = 'HR/Recruiting'
        vendor_info['description'] = 'Recruitment and talent acquisition services'
        vendor_info['recommendation'] = 'Consolidate'

    elif any(x in name_lower for x in ['law', 'legal', 'solicitor', 'attorney', 'lawyer']):
        vendor_info['department'] = 'Legal'
        vendor_info['description'] = 'Legal services and counsel'
        vendor_info['recommendation'] = 'Optimize' if spend > 10000 else 'Consolidate'

    elif any(x in name_lower for x in ['google', 'microsoft', 'adobe', 'slack', 'trello']):
        vendor_info['department'] = 'IT/Software'
        vendor_info['description'] = 'Business productivity software'
        vendor_info['recommendation'] = 'Optimize'

    elif any(x in name_lower for x in ['infosys', 'consulting', 'advisory']):
        vendor_info['department'] = 'Professional Services'
        vendor_info['description'] = 'Management and technology consulting'
        vendor_info['recommendation'] = 'Optimize'

    elif any(x in name_lower for x in ['marketing', 'cognism', 'uberflip', 'semrush']):
        vendor_info['department'] = 'Marketing'
        vendor_info['description'] = 'Marketing automation and analytics tools'
        vendor_info['recommendation'] = 'Consolidate'

    elif any(x in name_lower for x in ['phone', 'telecom', 'telefonica', 'telekom', 't-mobile', 'vodafone']):
        vendor_info['department'] = 'Communications'
        vendor_info['description'] = 'Telecommunications services'
        vendor_info['recommendation'] = 'Consolidate'

    elif any(x in name_lower for x in ['sage', 'planful', 'workato', 'kimble']):
        vendor_info['department'] = 'Finance/Accounting'
        vendor_info['description'] = 'Financial planning and accounting software'
        vendor_info['recommendation'] = 'Consolidate'

    elif any(x in name_lower for x in ['hotel', 'resort', 'restaurant', 'catering', 'food']):
        vendor_info['department'] = 'Travel'
        vendor_info['description'] = 'Corporate hospitality and catering'
        vendor_info['recommendation'] = 'Terminate' if spend < 1000 else 'Optimize'

    elif any(x in name_lower for x in ['parking', 'transport', 'taxi', 'uber']):
        vendor_info['department'] = 'Travel'
        vendor_info['description'] = 'Transportation and parking services'
        vendor_info['recommendation'] = 'Terminate' if spend < 500 else 'Optimize'

    elif any(x in name_lower for x in ['peakon', 'performancepro']):
        vendor_info['department'] = 'HR/Recruiting'
        vendor_info['description'] = 'Employee engagement and performance tools'
        vendor_info['recommendation'] = 'Consolidate'

    elif any(x in name_lower for x in ['jetbrains', 'github', 'gitlab', 'npm']):
        vendor_info['department'] = 'R&D'
        vendor_info['description'] = 'Developer tools and services'
        vendor_info['recommendation'] = 'Optimize'

    elif any(x in name_lower for x in ['docusign', 'intralinks']):
        vendor_info['department'] = 'IT/Software'
        vendor_info['description'] = 'Document management and e-signature'
        vendor_info['recommendation'] = 'Consolidate'

    elif any(x in name_lower for x in ['gym', 'fitness', 'sport', 'benefit']):
        vendor_info['department'] = 'HR/Recruiting'
        vendor_info['description'] = 'Employee wellness and fitness benefits'
        vendor_info['recommendation'] = 'Optimize'

    else:
        # Default categorization based on spend
        vendor_info['department'] = 'Other'
        vendor_info['description'] = 'Business services vendor'

        if spend < 1000:
            vendor_info['recommendation'] = 'Terminate'
        elif spend < 5000:
            vendor_info['recommendation'] = 'Terminate' if spend < 2000 else 'Consolidate'
        else:
            vendor_info['recommendation'] = 'Optimize'

    return vendor_info

def main():
    """Main analysis function"""
    print("="*80)
    print("VENDOR SPEND ANALYSIS - DIRECT EXECUTION")
    print("="*80)
    print()

    # Read CSV
    print("Reading vendor data...")
    vendors = []
    input_file = "Vendor Analysis Assessment – David Marceau.csv"

    with open(input_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            vendor_name = row[' Vendor Name '].strip()
            annual_spend = row['Last 12 months Cost (USD)'].strip()

            if vendor_name and vendor_name != '(Blank)':
                vendor_info = categorize_vendor(vendor_name, annual_spend)
                vendors.append(vendor_info)

    print(f"✓ Loaded {len(vendors)} vendors")
    print()

    # Analysis summary
    print("Analysis Summary:")
    terminate_count = sum(1 for v in vendors if v['recommendation'] == 'Terminate')
    consolidate_count = sum(1 for v in vendors if v['recommendation'] == 'Consolidate')
    optimize_count = sum(1 for v in vendors if v['recommendation'] == 'Optimize')

    print(f"  - Terminate: {terminate_count} vendors")
    print(f"  - Consolidate: {consolidate_count} vendors")
    print(f"  - Optimize: {optimize_count} vendors")
    print()

    # Export results
    print("Exporting results...")
    output_file = "Vendor_Analysis_Results.csv"

    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['Vendor Name', 'Department', 'Last 12 months Cost (USD)',
                     '1-line Description on what the Vendor does',
                     'Suggestions (Consolidate / Terminate / Optimize costs)']
        writer = csv.DictWriter(f, fieldnames=fieldnames)

        writer.writeheader()
        for v in vendors:
            writer.writerow({
                'Vendor Name': v['name'],
                'Department': v['department'],
                'Last 12 months Cost (USD)': v['annual_spend'],
                '1-line Description on what the Vendor does': v['description'],
                'Suggestions (Consolidate / Terminate / Optimize costs)': v['recommendation']
            })

    print(f"✓ Results exported to: {output_file}")
    print()
    print("="*80)
    print("ANALYSIS COMPLETE")
    print("="*80)

if __name__ == "__main__":
    main()
