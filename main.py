"""
Vendor Spend Analysis Application
Main orchestrator for automated vendor analysis and cost optimization

Author: VP of Operations
Purpose: Analyze vendor spend, identify savings opportunities, generate executive reports
"""

import os
import sys
from dotenv import load_dotenv
from google_sheets_client import GoogleSheetsClient
from vendor_analyzer import VendorAnalyzer
from opportunity_finder import OpportunityFinder
from memo_generator import MemoGenerator
from methodology_writer import MethodologyWriter


class VendorAnalysisApp:
    """Main application class for vendor spend analysis"""

    def __init__(self, spreadsheet_id: str):
        """
        Initialize the vendor analysis application

        Args:
            spreadsheet_id: Google Sheets spreadsheet ID
        """
        # Load environment variables
        load_dotenv()

        # Validate API key
        if not os.getenv('ANTHROPIC_API_KEY'):
            raise ValueError(
                "ANTHROPIC_API_KEY not found. Please set it in .env file or environment."
            )

        # Initialize components
        print("Initializing Vendor Analysis Application...")
        self.spreadsheet_id = spreadsheet_id
        self.sheets_client = GoogleSheetsClient(spreadsheet_id)
        self.vendor_analyzer = VendorAnalyzer()
        self.opportunity_finder = OpportunityFinder()
        self.memo_generator = MemoGenerator()
        self.methodology_writer = MethodologyWriter()

        # Storage for analysis results
        self.vendors = []
        self.analyzed_vendors = []
        self.opportunities = []
        self.analysis_summary = {}
        self.executive_memo = ""

        print("[OK] Application initialized successfully\n")

    def run_full_analysis(self):
        """Execute the complete vendor analysis workflow"""
        print("="*80)
        print("VENDOR SPEND ANALYSIS - FULL EXECUTION")
        print("="*80)
        print()

        # Part 1: Analyze Vendor Data
        self.part1_analyze_vendors()

        # Part 2: Identify Strategic Opportunities
        self.part2_identify_opportunities()

        # Part 3: Generate Methodology Documentation
        self.part3_document_methodology()

        # Part 4: Create Executive Memo
        self.part4_create_executive_memo()

        # Final summary
        self.print_final_summary()

    def part1_analyze_vendors(self):
        """Part 1: Analyze vendor data and categorize"""
        print("PART 1: VENDOR ANALYSIS")
        print("-" * 80)

        # Step 1.1: Retrieve vendor data
        self.methodology_writer.log_step("Retrieving vendor data from Google Sheets")
        self.vendors = self.sheets_client.get_all_vendors()
        print(f"[OK] Retrieved {len(self.vendors)} vendors from spreadsheet")

        if not self.vendors:
            print("ERROR: No vendors found in spreadsheet")
            sys.exit(1)

        # Step 1.2: Analyze vendors (categorize, describe, recommend)
        self.methodology_writer.log_step(
            f"Analyzing {len(self.vendors)} vendors using Claude AI"
        )
        print(f"\nAnalyzing vendors (this may take a few minutes)...")

        self.analyzed_vendors = self.vendor_analyzer.analyze_vendor_batch(
            self.vendors,
            batch_size=20
        )

        print(f"[OK] Analysis complete for {len(self.analyzed_vendors)} vendors")

        # Step 1.3: Write results back to Google Sheets
        self.methodology_writer.log_step(
            "Writing vendor analysis results to Google Sheets"
        )
        print("\nUpdating Google Sheets with analysis results...")

        self.sheets_client.update_vendor_analysis(self.analyzed_vendors)

        print("[OK] Vendor Analysis Assessment tab updated")

        # Generate summary statistics
        self.analysis_summary = self.vendor_analyzer.get_analysis_summary(
            self.analyzed_vendors
        )

        print(f"\nAnalysis Summary:")
        print(f"  - Terminate: {self.analysis_summary['terminate_count']} vendors")
        print(f"  - Consolidate: {self.analysis_summary['consolidate_count']} vendors")
        print(f"  - Optimize: {self.analysis_summary['optimize_count']} vendors")
        print()

    def part2_identify_opportunities(self):
        """Part 2: Identify and document top 3 strategic opportunities"""
        print("PART 2: STRATEGIC OPPORTUNITIES")
        print("-" * 80)

        self.methodology_writer.log_step(
            "Identifying top 3 cost-saving opportunities"
        )

        print("Analyzing vendor data to identify top opportunities...")

        self.opportunities = self.opportunity_finder.find_top_opportunities(
            self.analyzed_vendors,
            top_n=3
        )

        print(f"[OK] Identified {len(self.opportunities)} strategic opportunities")

        # Display opportunities
        print("\nTop 3 Opportunities:")
        for i, opp in enumerate(self.opportunities, 1):
            print(f"\n  {i}. {opp.get('title', 'N/A')}")
            print(f"     Savings: {opp.get('est_savings', '$0')}")
            print(f"     {opp.get('explanation', '')[:80]}...")

        # Write to Google Sheets
        self.methodology_writer.log_step(
            "Writing top opportunities to Google Sheets"
        )
        print("\nUpdating Top 3 Opportunities tab...")

        self.sheets_client.write_top_opportunities(self.opportunities)

        print("[OK] Top 3 Opportunities tab updated")
        print()

    def part3_document_methodology(self):
        """Part 3: Create methodology documentation"""
        print("PART 3: METHODOLOGY DOCUMENTATION")
        print("-" * 80)

        self.methodology_writer.log_step(
            "Generating comprehensive methodology document"
        )

        print("Creating methodology documentation...")

        methodology_content = self.methodology_writer.generate_methodology_document(
            self.analysis_summary,
            self.opportunities,
            len(self.analyzed_vendors)
        )

        # Save to file
        output_dir = os.path.dirname(os.path.abspath(__file__))
        filepath = self.methodology_writer.save_methodology(
            methodology_content,
            output_dir
        )

        print(f"[OK] Methodology document created: {os.path.basename(filepath)}")
        print()

    def part4_create_executive_memo(self):
        """Part 4: Generate and publish executive memo"""
        print("PART 4: EXECUTIVE MEMO")
        print("-" * 80)

        self.methodology_writer.log_step(
            "Generating executive memo for CEO/CFO"
        )

        print("Generating executive memo for senior leadership...")

        self.executive_memo = self.memo_generator.generate_executive_memo(
            self.opportunities,
            self.analysis_summary,
            self.analyzed_vendors
        )

        print("[OK] Executive memo generated")

        # Write to Google Sheets
        self.methodology_writer.log_step(
            "Publishing executive memo to Recommendations tab"
        )
        print("Publishing memo to Recommendations tab...")

        self.sheets_client.write_executive_memo(self.executive_memo)

        print("[OK] Recommendations tab updated with executive memo")
        print()

    def print_final_summary(self):
        """Print final execution summary"""
        print("="*80)
        print("ANALYSIS COMPLETE")
        print("="*80)
        print()
        print("Summary of Results:")
        print(f"  • Vendors Analyzed: {len(self.analyzed_vendors)}")
        print(f"  • Termination Candidates: {self.analysis_summary['terminate_count']}")
        print(f"  • Consolidation Opportunities: {self.analysis_summary['consolidate_count']}")
        print(f"  • Optimization Targets: {self.analysis_summary['optimize_count']}")
        print()

        # Calculate total savings
        total_savings = sum(
            self._parse_spend(opp.get('est_savings', '0'))
            for opp in self.opportunities
        )

        print(f"  • Total Estimated Savings: ${total_savings:,.0f}")
        print()

        print("Deliverables:")
        print("  [OK] Vendor Analysis Assessment tab (updated)")
        print("  [OK] Top 3 Opportunities tab (updated)")
        print("  [OK] Recommendations tab (executive memo)")
        print("  [OK] Methodology documentation (local file)")
        print()

        print("Next Steps:")
        print("  1. Review the executive memo in the Recommendations tab")
        print("  2. Share with CEO and CFO for approval")
        print("  3. Schedule vendor consolidation/optimization initiatives")
        print("  4. Set up quarterly review process")
        print()

        print("Google Sheets URL:")
        print(f"  https://docs.google.com/spreadsheets/d/{self.spreadsheet_id}/edit")
        print()

    def _parse_spend(self, spend_str: str) -> float:
        """Parse spend string to float"""
        try:
            clean_str = str(spend_str).replace('$', '').replace(',', '').strip()
            return float(clean_str)
        except (ValueError, AttributeError):
            return 0.0


def main():
    """Main entry point for the application"""
    print("\n" + "="*80)
    print("VENDOR SPEND ANALYSIS APPLICATION")
    print("="*80)
    print()

    # Google Sheets ID (extract from URL)
    SPREADSHEET_ID = "1SQounNttfOm0qFavdrWlMKlL0n-YAiZs8413oclGPvw"

    try:
        # Create and run application
        app = VendorAnalysisApp(SPREADSHEET_ID)
        app.run_full_analysis()

        print("="*80)
        print("SUCCESS: Analysis completed successfully!")
        print("="*80)
        print()

    except KeyboardInterrupt:
        print("\n\nAnalysis interrupted by user.")
        sys.exit(1)

    except Exception as e:
        print(f"\n\nERROR: Analysis failed with error:")
        print(f"  {type(e).__name__}: {str(e)}")
        print("\nPlease check:")
        print("  1. ANTHROPIC_API_KEY is set in .env file")
        print("  2. Google Sheets credentials.json is present")
        print("  3. Internet connection is active")
        print("  4. Spreadsheet URL is correct")
        sys.exit(1)


if __name__ == "__main__":
    main()
