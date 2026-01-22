"""
Vendor Analysis Module
Uses AI to categorize vendors, create descriptions, and make recommendations
"""

import anthropic
import os
import json
from typing import List, Dict
import time


class VendorAnalyzer:
    """Analyzes vendors using Claude AI to categorize and recommend actions"""

    def __init__(self, api_key=None):
        """
        Initialize the vendor analyzer

        Args:
            api_key: Anthropic API key (if None, reads from ANTHROPIC_API_KEY env var)
        """
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment variables")

        self.client = anthropic.Anthropic(api_key=self.api_key)

        # Standard department categories
        self.departments = [
            "IT/Software",
            "Marketing",
            "Sales",
            "HR/Recruiting",
            "Finance/Accounting",
            "Legal",
            "Operations",
            "Customer Support",
            "R&D",
            "Security",
            "Infrastructure/Cloud",
            "Data/Analytics",
            "Communications",
            "Travel",
            "Office/Facilities",
            "Professional Services",
            "Other"
        ]

    def analyze_vendor_batch(self, vendors: List[Dict], batch_size: int = 20) -> List[Dict]:
        """
        Analyze a batch of vendors at once for efficiency

        Args:
            vendors: List of vendor dictionaries
            batch_size: Number of vendors to process in one API call

        Returns:
            List of analyzed vendor dictionaries
        """
        analyzed_vendors = []

        # Process in batches to avoid token limits
        for i in range(0, len(vendors), batch_size):
            batch = vendors[i:i + batch_size]
            print(f"Analyzing vendors {i+1} to {min(i+batch_size, len(vendors))}...")

            analyzed_batch = self._analyze_batch(batch)
            analyzed_vendors.extend(analyzed_batch)

            # Small delay to avoid rate limits
            if i + batch_size < len(vendors):
                time.sleep(1)

        return analyzed_vendors

    def _analyze_batch(self, vendors: List[Dict]) -> List[Dict]:
        """
        Analyze a single batch of vendors using Claude

        Args:
            vendors: List of vendor dictionaries to analyze

        Returns:
            List of analyzed vendor dictionaries
        """
        # Create prompt with vendor list
        vendor_list = []
        for v in vendors:
            vendor_list.append({
                'name': v['name'],
                'annual_spend': v['annual_spend']
            })

        prompt = f"""You are a VP of Operations analyzing vendor spend for cost optimization.

Available departments: {', '.join(self.departments)}

For each vendor below:
1. Determine what the company does (their primary product/service)
2. Match them to the BEST department from the list above
3. Write a concise one-line description (max 10 words) of what they do
4. Recommend ONE action: "Terminate", "Consolidate", or "Optimize"
   - Terminate: Vendor likely no longer needed or provides minimal value
   - Consolidate: Multiple vendors serve similar functions, can streamline
   - Optimize: Useful vendor but opportunity to reduce cost/usage

Vendors to analyze:
{json.dumps(vendor_list, indent=2)}

Return your analysis as a JSON array with this exact structure:
[
  {{
    "name": "Vendor Name",
    "department": "Department Category",
    "description": "Brief description",
    "recommendation": "Terminate|Consolidate|Optimize",
    "reasoning": "Brief explanation of recommendation"
  }}
]

Be strategic and realistic. Consider:
- Low-spend vendors (<$5k/year) may be candidates for termination
- Similar tools/services suggest consolidation opportunities
- High-spend vendors (>$50k/year) are prime optimization targets
"""

        try:
            message = self.client.messages.create(
                model="claude-sonnet-4-5-20250929",
                max_tokens=4000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # Parse response
            response_text = message.content[0].text

            # Extract JSON from response (in case there's extra text)
            json_start = response_text.find('[')
            json_end = response_text.rfind(']') + 1

            if json_start >= 0 and json_end > json_start:
                json_text = response_text[json_start:json_end]
                analysis_results = json.loads(json_text)
            else:
                print("Warning: Could not parse JSON response")
                return vendors

            # Merge results back into vendor objects
            analyzed_vendors = []
            for vendor in vendors:
                # Find matching analysis
                matching_analysis = next(
                    (a for a in analysis_results if a['name'] == vendor['name']),
                    None
                )

                if matching_analysis:
                    vendor['department'] = matching_analysis['department']
                    vendor['description'] = matching_analysis['description']
                    vendor['recommendation'] = matching_analysis['recommendation']
                    vendor['reasoning'] = matching_analysis.get('reasoning', '')

                analyzed_vendors.append(vendor)

            return analyzed_vendors

        except Exception as e:
            print(f"Error analyzing batch: {e}")
            return vendors

    def analyze_single_vendor(self, vendor: Dict) -> Dict:
        """
        Analyze a single vendor (fallback method)

        Args:
            vendor: Vendor dictionary

        Returns:
            Analyzed vendor dictionary
        """
        prompt = f"""Analyze this vendor for a VP of Operations conducting cost optimization:

Vendor: {vendor['name']}
Annual Spend: {vendor['annual_spend']}

Available departments: {', '.join(self.departments)}

Provide:
1. Department category (from list above)
2. One-line description (max 10 words)
3. Recommendation: Terminate, Consolidate, or Optimize
4. Brief reasoning

Return as JSON:
{{
  "department": "category",
  "description": "brief description",
  "recommendation": "action",
  "reasoning": "explanation"
}}
"""

        try:
            message = self.client.messages.create(
                model="claude-sonnet-4-5-20250929",
                max_tokens=500,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            response_text = message.content[0].text

            # Extract JSON
            json_start = response_text.find('{')
            json_end = response_text.rfind('}') + 1

            if json_start >= 0 and json_end > json_start:
                json_text = response_text[json_start:json_end]
                result = json.loads(json_text)

                vendor.update(result)

            return vendor

        except Exception as e:
            print(f"Error analyzing vendor {vendor['name']}: {e}")
            return vendor

    def get_analysis_summary(self, vendors: List[Dict]) -> Dict:
        """
        Get summary statistics of the analysis

        Args:
            vendors: List of analyzed vendors

        Returns:
            Dictionary with summary statistics
        """
        total_vendors = len(vendors)

        # Count recommendations
        terminate_count = sum(1 for v in vendors if v.get('recommendation') == 'Terminate')
        consolidate_count = sum(1 for v in vendors if v.get('recommendation') == 'Consolidate')
        optimize_count = sum(1 for v in vendors if v.get('recommendation') == 'Optimize')

        # Count by department
        dept_counts = {}
        for v in vendors:
            dept = v.get('department', 'Unknown')
            dept_counts[dept] = dept_counts.get(dept, 0) + 1

        # Calculate spend by recommendation
        terminate_spend = sum(
            self._parse_spend(v.get('annual_spend', '0'))
            for v in vendors if v.get('recommendation') == 'Terminate'
        )
        consolidate_spend = sum(
            self._parse_spend(v.get('annual_spend', '0'))
            for v in vendors if v.get('recommendation') == 'Consolidate'
        )
        optimize_spend = sum(
            self._parse_spend(v.get('annual_spend', '0'))
            for v in vendors if v.get('recommendation') == 'Optimize'
        )

        return {
            'total_vendors': total_vendors,
            'terminate_count': terminate_count,
            'consolidate_count': consolidate_count,
            'optimize_count': optimize_count,
            'department_counts': dept_counts,
            'terminate_spend': terminate_spend,
            'consolidate_spend': consolidate_spend,
            'optimize_spend': optimize_spend
        }

    def _parse_spend(self, spend_str: str) -> float:
        """Parse spend string to float"""
        try:
            # Remove currency symbols and commas
            clean_str = str(spend_str).replace('$', '').replace(',', '').strip()
            return float(clean_str)
        except (ValueError, AttributeError):
            return 0.0
