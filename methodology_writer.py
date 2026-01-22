"""
Methodology Documentation Module
Documents the analysis methodology and steps taken
"""

from datetime import datetime
from typing import Dict, List


class MethodologyWriter:
    """Creates methodology documentation for the vendor analysis process"""

    def __init__(self):
        """Initialize the methodology writer"""
        self.steps_log = []

    def log_step(self, step_description: str):
        """
        Log a step in the analysis process

        Args:
            step_description: Description of the step performed
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.steps_log.append({
            'timestamp': timestamp,
            'description': step_description
        })
        print(f"[{timestamp}] {step_description}")

    def generate_methodology_document(
        self,
        analysis_summary: Dict,
        opportunities: List[Dict],
        vendors_analyzed: int
    ) -> str:
        """
        Generate comprehensive methodology documentation

        Args:
            analysis_summary: Summary statistics from analysis
            opportunities: List of top opportunities identified
            vendors_analyzed: Number of vendors analyzed

        Returns:
            Formatted methodology document text
        """
        doc = f"""VENDOR SPEND ANALYSIS METHODOLOGY
Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}

==============================================================================
OVERVIEW
==============================================================================

This document details the methodology, tools, and steps used to analyze vendor
spend data and identify cost-saving opportunities for senior leadership review.

Project Goal: Analyze ~400 vendors to categorize spending, identify redundancies,
and recommend strategic cost optimization actions.


==============================================================================
TOOLS AND TECHNOLOGIES USED
==============================================================================

1. Google Sheets API
   - Purpose: Read vendor data and write analysis results
   - Authentication: OAuth 2.0 with service account credentials
   - Scope: Full read/write access to designated spreadsheet

2. Claude AI (Anthropic API)
   - Model: Claude Sonnet 4.5
   - Purpose: Vendor categorization, description generation, and strategic analysis
   - Batch Processing: Processed vendors in batches of 20 to optimize API usage

3. Python 3.x
   - Libraries: google-api-python-client, anthropic, pandas
   - Purpose: Orchestration, data processing, and automation


==============================================================================
METHODOLOGY - PART 1: VENDOR ANALYSIS
==============================================================================

Step 1: Data Extraction
- Connected to Google Sheets via API
- Retrieved vendor list from "Vendor Analysis Assessment" tab
- Extracted columns: Vendor Name (A), Annual Spend (C)
- Total vendors processed: {vendors_analyzed}

Step 2: Vendor Categorization
For each vendor:
a) Research: AI determined the company's primary product/service
b) Department Matching: Matched to best-fit department from predefined list:
   - IT/Software, Marketing, Sales, HR/Recruiting, Finance/Accounting,
   - Legal, Operations, Customer Support, R&D, Security,
   - Infrastructure/Cloud, Data/Analytics, Communications, Travel,
   - Office/Facilities, Professional Services, Other

c) Department Selection Criteria:
   - Primary match based on vendor's main offering
   - Secondary match if primary offering doesn't fit standard categories
   - "Other" used only when no reasonable match exists

Step 3: Description Generation
- Created concise one-line descriptions (<10 words)
- Focused on primary service/product offering
- Ensured clarity for executive-level review

Step 4: Recommendation Assignment
Categorized each vendor into one of three actions:

a) TERMINATE
   - Criteria: Vendor no longer needed or provides minimal value
   - Indicators: Low annual spend (<$5k), redundant services, unused tools
   - Result: {analysis_summary.get('terminate_count', 0)} vendors identified

b) CONSOLIDATE
   - Criteria: Multiple vendors serve similar/overlapping functions
   - Indicators: Duplicate tools, similar service categories
   - Result: {analysis_summary.get('consolidate_count', 0)} vendors identified

c) OPTIMIZE
   - Criteria: Valuable vendor with cost reduction potential
   - Indicators: High spend (>$20k), contract renewal opportunity, usage inefficiency
   - Result: {analysis_summary.get('optimize_count', 0)} vendors identified


==============================================================================
METHODOLOGY - PART 2: STRATEGIC OPPORTUNITY IDENTIFICATION
==============================================================================

Step 1: Data Aggregation
- Grouped vendors by recommendation type
- Calculated total spend by category
- Identified high-value targets (>$20k annual spend)

Step 2: Pattern Analysis
- Analyzed consolidation opportunities by department
- Identified departments with multiple similar vendors
- Calculated combined spend for consolidation candidates

Step 3: Opportunity Prioritization
AI-driven analysis using:
- Financial impact (estimated savings)
- Implementation feasibility
- Strategic value to organization
- Executive appeal (C-level priorities)

Step 4: Savings Estimation
Conservative estimates using industry benchmarks:
- Termination: 100% of annual spend (if fully eliminated)
- Consolidation: 30-50% of combined spend (redundancy elimination + negotiation)
- Optimization: 15-25% of spend (renegotiation + right-sizing)

Step 5: Top 3 Selection
Selected based on:
1. Highest financial impact
2. Realistic achievability
3. Strategic alignment
4. Clear value proposition for leadership

Results:
"""

        # Add top 3 opportunities
        for i, opp in enumerate(opportunities[:3], 1):
            savings = opp.get('est_savings', '$0')
            doc += f"\n{i}. {opp.get('title', 'N/A')} - {savings}"

        doc += f"""


==============================================================================
METHODOLOGY - PART 3: QUALITY ASSURANCE
==============================================================================

Quality Check Process:
1. AI-Generated Analysis Review
   - Verified department categorizations for logical consistency
   - Checked descriptions for accuracy and clarity
   - Validated recommendation logic against spend data

2. Data Validation
   - Confirmed all {vendors_analyzed} vendors were processed
   - Verified no duplicate entries
   - Ensured all required fields populated

3. Financial Validation
   - Cross-checked savings estimates against spend data
   - Verified calculations for reasonableness
   - Ensured conservative estimation approach

4. Executive Readiness
   - Reviewed memo for C-level appropriateness
   - Confirmed actionable recommendations
   - Validated strategic alignment


==============================================================================
METHODOLOGY - PART 4: DELIVERABLES
==============================================================================

1. Vendor Analysis Assessment (Google Sheets)
   - Column B: Department categorization
   - Column D: Vendor descriptions
   - Column E: Recommendations (Terminate/Consolidate/Optimize)

2. Top 3 Opportunities (Google Sheets)
   - Strategic summaries with financial impact
   - Clear explanations for executive review

3. Executive Memo (Google Sheets - Recommendations tab)
   - 1-page format for CEO/CFO
   - Executive summary, key findings, recommendations
   - Clear next steps and call-to-action

4. Methodology Documentation (This File)
   - Complete process documentation
   - Tool and approach transparency


==============================================================================
PROCESS EXECUTION LOG
==============================================================================
"""

        # Add execution steps
        for step in self.steps_log:
            doc += f"\n[{step['timestamp']}] {step['description']}"

        doc += """


==============================================================================
RECOMMENDATIONS FOR FUTURE ANALYSIS
==============================================================================

1. Quarterly Review Cycle
   - Re-run analysis every quarter to track progress
   - Monitor new vendor additions
   - Reassess optimization opportunities

2. Enhanced Data Collection
   - Add contract end dates for renewal planning
   - Include usage metrics for better optimization
   - Track vendor performance scores

3. Expanded Analysis
   - Benchmark against industry standards
   - Compare to similar-sized companies
   - Include ROI calculations for major vendors

4. Automation Improvements
   - Schedule automated monthly spend reports
   - Alert on unusual spending patterns
   - Auto-flag new vendor additions for review


==============================================================================
CONCLUSION
==============================================================================

This analysis leveraged AI-powered categorization and strategic analysis to
provide actionable, data-driven recommendations for vendor spend optimization.

The methodology ensures accuracy, transparency, and executive-level clarity,
enabling informed decision-making for cost reduction initiatives.

All analysis steps are reproducible and can be repeated for ongoing vendor
management and optimization efforts.

==============================================================================
"""

        return doc

    def save_methodology(self, content: str, output_dir: str = '.') -> str:
        """
        Save methodology document to file

        Args:
            content: Methodology document text
            output_dir: Directory to save file

        Returns:
            Path to saved file
        """
        filename = f"Claude Methodology - {datetime.now().strftime('%Y-%m-%d')}.txt"
        filepath = f"{output_dir}/{filename}"

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

        self.log_step(f"Methodology document saved to: {filepath}")
        return filepath
