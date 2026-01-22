"""
Opportunity Finder Module
Identifies top cost-saving opportunities from vendor analysis
"""

import anthropic
import os
import json
from typing import List, Dict
from collections import defaultdict


class OpportunityFinder:
    """Finds and prioritizes cost-saving opportunities"""

    def __init__(self, api_key=None):
        """
        Initialize the opportunity finder

        Args:
            api_key: Anthropic API key (if None, reads from ANTHROPIC_API_KEY env var)
        """
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment variables")

        self.client = anthropic.Anthropic(api_key=self.api_key)

    def find_top_opportunities(self, vendors: List[Dict], top_n: int = 3) -> List[Dict]:
        """
        Find the top N cost-saving opportunities

        Args:
            vendors: List of analyzed vendor dictionaries
            top_n: Number of top opportunities to return (default 3)

        Returns:
            List of opportunity dictionaries with title, explanation, and est_savings
        """
        # Group vendors by recommendation type and department
        grouped = self._group_vendors(vendors)

        # Prepare data for AI analysis
        analysis_data = {
            'terminate_vendors': grouped['terminate'],
            'consolidate_by_dept': grouped['consolidate_by_dept'],
            'optimize_high_value': grouped['optimize_high_value'],
            'total_spend': sum(self._parse_spend(v.get('annual_spend', '0')) for v in vendors)
        }

        # Use AI to identify strategic opportunities
        opportunities = self._generate_opportunities(analysis_data, vendors)

        # Sort by estimated savings and return top N
        sorted_opportunities = sorted(
            opportunities,
            key=lambda x: self._parse_spend(str(x.get('est_savings', '0'))),
            reverse=True
        )

        return sorted_opportunities[:top_n]

    def _group_vendors(self, vendors: List[Dict]) -> Dict:
        """
        Group vendors by various criteria for opportunity analysis

        Args:
            vendors: List of vendor dictionaries

        Returns:
            Dictionary with grouped vendor data
        """
        terminate = []
        consolidate_by_dept = defaultdict(list)
        optimize_high_value = []

        for vendor in vendors:
            rec = vendor.get('recommendation', '')
            spend = self._parse_spend(vendor.get('annual_spend', '0'))

            if rec == 'Terminate':
                terminate.append(vendor)

            elif rec == 'Consolidate':
                dept = vendor.get('department', 'Other')
                consolidate_by_dept[dept].append(vendor)

            elif rec == 'Optimize' and spend > 20000:  # High-value targets
                optimize_high_value.append(vendor)

        return {
            'terminate': terminate,
            'consolidate_by_dept': dict(consolidate_by_dept),
            'optimize_high_value': optimize_high_value
        }

    def _generate_opportunities(self, analysis_data: Dict, all_vendors: List[Dict]) -> List[Dict]:
        """
        Use AI to generate strategic opportunities

        Args:
            analysis_data: Grouped vendor data
            all_vendors: Complete list of vendors for context

        Returns:
            List of opportunity dictionaries
        """
        # Prepare summary for AI
        terminate_summary = []
        for v in analysis_data['terminate_vendors'][:20]:  # Limit for token management
            terminate_summary.append({
                'name': v['name'],
                'spend': v.get('annual_spend'),
                'dept': v.get('department'),
                'reason': v.get('reasoning', '')
            })

        consolidate_summary = {}
        for dept, vendors in analysis_data['consolidate_by_dept'].items():
            if len(vendors) >= 2:  # Only departments with multiple consolidation candidates
                consolidate_summary[dept] = {
                    'count': len(vendors),
                    'vendors': [{'name': v['name'], 'spend': v.get('annual_spend')} for v in vendors[:10]],
                    'total_spend': sum(self._parse_spend(v.get('annual_spend', '0')) for v in vendors)
                }

        optimize_summary = []
        for v in sorted(analysis_data['optimize_high_value'],
                       key=lambda x: self._parse_spend(x.get('annual_spend', '0')),
                       reverse=True)[:15]:
            optimize_summary.append({
                'name': v['name'],
                'spend': v.get('annual_spend'),
                'dept': v.get('department'),
                'reason': v.get('reasoning', '')
            })

        prompt = f"""You are a VP of Operations identifying the TOP 3 highest-impact cost-saving opportunities for senior leadership.

VENDOR ANALYSIS SUMMARY:
Total Annual Spend: ${analysis_data['total_spend']:,.2f}

TERMINATION CANDIDATES ({len(analysis_data['terminate_vendors'])} vendors):
{json.dumps(terminate_summary, indent=2)}

CONSOLIDATION OPPORTUNITIES (by department):
{json.dumps(consolidate_summary, indent=2)}

HIGH-VALUE OPTIMIZATION TARGETS:
{json.dumps(optimize_summary, indent=2)}

Based on this data, identify the TOP 3 strategic opportunities that will:
1. Deliver the highest financial impact
2. Be realistic and achievable
3. Address systemic issues (not just individual vendors)
4. Resonate with C-level executives

For EACH opportunity, provide:
- A compelling title (e.g., "IT Tools Consolidation")
- A clear explanation (2-3 sentences) of what it is and why it matters
- A realistic estimated annual savings (be conservative but specific)

SAVINGS ESTIMATION GUIDELINES:
- Termination: 100% of annual spend (if truly eliminated)
- Consolidation: 30-50% of combined spend (from eliminating redundancy + negotiation)
- Optimization: 15-25% of spend (from renegotiation, right-sizing, or usage reduction)

Return EXACTLY 3 opportunities as a JSON array:
[
  {{
    "title": "Clear, executive-friendly title",
    "explanation": "Compelling 2-3 sentence explanation with specific details",
    "est_savings": "$XX,XXX",
    "impact_score": 1-10
  }}
]

Be strategic. Focus on opportunities that combine multiple vendors or address significant spend areas.
"""

        try:
            message = self.client.messages.create(
                model="claude-sonnet-4-5-20250929",
                max_tokens=2000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            response_text = message.content[0].text

            # Extract JSON
            json_start = response_text.find('[')
            json_end = response_text.rfind(']') + 1

            if json_start >= 0 and json_end > json_start:
                json_text = response_text[json_start:json_end]
                opportunities = json.loads(json_text)
                return opportunities
            else:
                print("Warning: Could not parse opportunities JSON")
                return self._create_fallback_opportunities(analysis_data)

        except Exception as e:
            print(f"Error generating opportunities: {e}")
            return self._create_fallback_opportunities(analysis_data)

    def _create_fallback_opportunities(self, analysis_data: Dict) -> List[Dict]:
        """
        Create fallback opportunities if AI generation fails

        Args:
            analysis_data: Grouped vendor data

        Returns:
            List of basic opportunity dictionaries
        """
        opportunities = []

        # Opportunity 1: Terminate low-value vendors
        if analysis_data['terminate_vendors']:
            terminate_savings = sum(
                self._parse_spend(v.get('annual_spend', '0'))
                for v in analysis_data['terminate_vendors']
            )
            opportunities.append({
                'title': 'Eliminate Unused/Low-Value Vendors',
                'explanation': f"Terminate {len(analysis_data['terminate_vendors'])} vendors that provide minimal value or are no longer needed. This includes redundant tools and services with low utilization.",
                'est_savings': f"${terminate_savings:,.0f}"
            })

        # Opportunity 2: Consolidate by department
        if analysis_data['consolidate_by_dept']:
            # Find department with most consolidation potential
            top_dept = max(
                analysis_data['consolidate_by_dept'].items(),
                key=lambda x: len(x[1])
            )
            dept_name, dept_vendors = top_dept
            dept_spend = sum(self._parse_spend(v.get('annual_spend', '0')) for v in dept_vendors)
            est_savings = dept_spend * 0.35  # 35% savings estimate

            opportunities.append({
                'title': f'{dept_name} Tools Consolidation',
                'explanation': f"Consolidate {len(dept_vendors)} {dept_name} vendors to eliminate redundancy and improve efficiency. Standardize on fewer platforms with better negotiated rates.",
                'est_savings': f"${est_savings:,.0f}"
            })

        # Opportunity 3: Optimize high-value vendors
        if analysis_data['optimize_high_value']:
            top_optimize = sorted(
                analysis_data['optimize_high_value'],
                key=lambda x: self._parse_spend(x.get('annual_spend', '0')),
                reverse=True
            )[:5]
            optimize_spend = sum(self._parse_spend(v.get('annual_spend', '0')) for v in top_optimize)
            est_savings = optimize_spend * 0.20  # 20% savings estimate

            opportunities.append({
                'title': 'High-Value Vendor Renegotiation',
                'explanation': f"Renegotiate contracts with top {len(top_optimize)} highest-spend vendors. Focus on volume discounts, annual commitments, and right-sizing subscriptions.",
                'est_savings': f"${est_savings:,.0f}"
            })

        return opportunities[:3]

    def _parse_spend(self, spend_str: str) -> float:
        """Parse spend string to float"""
        try:
            clean_str = str(spend_str).replace('$', '').replace(',', '').strip()
            return float(clean_str)
        except (ValueError, AttributeError):
            return 0.0
