"""
Executive Memo Generator Module
Creates executive-level summaries for C-suite consumption
"""

import anthropic
import os
import json
from typing import List, Dict
from datetime import datetime


class MemoGenerator:
    """Generates executive memos for vendor analysis results"""

    def __init__(self, api_key=None):
        """
        Initialize the memo generator

        Args:
            api_key: Anthropic API key (if None, reads from ANTHROPIC_API_KEY env var)
        """
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment variables")

        self.client = anthropic.Anthropic(api_key=self.api_key)

    def generate_executive_memo(
        self,
        opportunities: List[Dict],
        analysis_summary: Dict,
        vendors: List[Dict]
    ) -> str:
        """
        Generate a 1-page executive memo for CEO/CFO

        Args:
            opportunities: List of top 3 opportunities
            analysis_summary: Summary statistics from vendor analysis
            vendors: Complete list of analyzed vendors

        Returns:
            Formatted executive memo text
        """
        # Calculate total potential savings
        total_savings = sum(
            self._parse_spend(opp.get('est_savings', '0'))
            for opp in opportunities
        )

        # Prepare data for memo generation
        memo_data = {
            'date': datetime.now().strftime('%B %d, %Y'),
            'total_vendors': analysis_summary['total_vendors'],
            'total_annual_spend': sum(
                self._parse_spend(v.get('annual_spend', '0')) for v in vendors
            ),
            'terminate_count': analysis_summary['terminate_count'],
            'consolidate_count': analysis_summary['consolidate_count'],
            'optimize_count': analysis_summary['optimize_count'],
            'opportunities': opportunities,
            'total_potential_savings': total_savings,
            'savings_percentage': (total_savings / sum(
                self._parse_spend(v.get('annual_spend', '0')) for v in vendors
            )) * 100 if vendors else 0
        }

        prompt = f"""You are the VP of Operations writing a 1-page executive memo to the CEO and CFO about vendor spend optimization.

ANALYSIS RESULTS:
- Total Vendors Analyzed: {memo_data['total_vendors']}
- Total Annual Spend: ${memo_data['total_annual_spend']:,.0f}
- Vendors to Terminate: {memo_data['terminate_count']}
- Vendors to Consolidate: {memo_data['consolidate_count']}
- Vendors to Optimize: {memo_data['optimize_count']}

TOP 3 OPPORTUNITIES:
{json.dumps(opportunities, indent=2)}

TOTAL POTENTIAL SAVINGS: ${memo_data['total_potential_savings']:,.0f} ({memo_data['savings_percentage']:.1f}% of spend)

Write a compelling 1-page executive memo that:
1. Uses professional business memo format (TO/FROM/DATE/RE)
2. Starts with a clear executive summary (2-3 sentences)
3. Presents the 3 key opportunities with impact and rationale
4. Includes a clear call-to-action for next steps
5. Is persuasive but realistic
6. Uses language appropriate for C-level executives
7. Focuses on strategic value, not just cost savings

Keep it to approximately 400-500 words. Be concise and impactful.
"""

        try:
            message = self.client.messages.create(
                model="claude-sonnet-4-5-20250929",
                max_tokens=2000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            memo_text = message.content[0].text
            return memo_text

        except Exception as e:
            print(f"Error generating memo: {e}")
            return self._create_fallback_memo(memo_data)

    def _create_fallback_memo(self, memo_data: Dict) -> str:
        """
        Create a basic memo if AI generation fails

        Args:
            memo_data: Dictionary with memo data

        Returns:
            Basic formatted memo text
        """
        memo = f"""MEMORANDUM

TO:      CEO, CFO
FROM:    VP of Operations
DATE:    {memo_data['date']}
RE:      Vendor Spend Optimization Analysis

EXECUTIVE SUMMARY

I have completed a comprehensive analysis of our {memo_data['total_vendors']} vendors representing ${memo_data['total_annual_spend']:,.0f} in annual spend. This analysis identified ${memo_data['total_potential_savings']:,.0f} in potential annual savings ({memo_data['savings_percentage']:.1f}% of total vendor spend) through strategic vendor management.

KEY FINDINGS

Our vendor portfolio shows significant optimization opportunities:
- {memo_data['terminate_count']} vendors identified for termination (unused/redundant)
- {memo_data['consolidate_count']} vendors marked for consolidation (overlapping services)
- {memo_data['optimize_count']} vendors with cost reduction potential

TOP 3 STRATEGIC OPPORTUNITIES

"""
        for i, opp in enumerate(memo_data['opportunities'][:3], 1):
            memo += f"""{i}. {opp.get('title', 'Opportunity')} ({opp.get('est_savings', '$0')})
   {opp.get('explanation', 'Cost savings opportunity identified.')}

"""

        memo += f"""NEXT STEPS

1. Review and approve recommended vendor changes
2. Initiate contract renegotiations for high-value vendors
3. Develop consolidation plan for overlapping services
4. Implement quarterly vendor spend reviews

This initiative represents a significant opportunity to improve operational efficiency while reducing costs. I recommend we move forward with implementation beginning next quarter.
"""

        return memo

    def _parse_spend(self, spend_str: str) -> float:
        """Parse spend string to float"""
        try:
            clean_str = str(spend_str).replace('$', '').replace(',', '').strip()
            return float(clean_str)
        except (ValueError, AttributeError):
            return 0.0
