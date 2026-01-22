# Vendor Spend Analysis Application

An automated Python application that analyzes vendor spend data, categorizes vendors, identifies cost-saving opportunities, and generates executive-level reports for senior leadership.

## Overview

This application was built for a VP of Operations to analyze ~400 vendors and identify strategic cost optimization opportunities. It uses AI-powered analysis (Claude API) to categorize vendors, generate descriptions, make strategic recommendations, and create executive summaries suitable for CEO/CFO review.

### Key Features

- **Automated Vendor Categorization**: AI-driven department assignment for each vendor
- **Smart Recommendations**: Classifies vendors as Terminate, Consolidate, or Optimize
- **Strategic Analysis**: Identifies top 3 cost-saving opportunities with financial impact
- **Executive Reporting**: Generates C-level memos with actionable insights
- **Google Sheets Integration**: Reads and writes directly to Google Sheets
- **Complete Documentation**: Auto-generates methodology documentation

## Project Structure

```
trilogy/
├── main.py                      # Main application orchestrator
├── google_sheets_client.py      # Google Sheets API integration
├── vendor_analyzer.py           # AI-powered vendor analysis
├── opportunity_finder.py        # Cost-saving opportunity identification
├── memo_generator.py            # Executive memo generation
├── methodology_writer.py        # Methodology documentation
├── requirements.txt             # Python dependencies
├── .env.template                # Environment variable template
├── README.md                    # This file
└── credentials.json             # Google API credentials (you must provide)
```

## Prerequisites

### 1. Python
- Python 3.8 or higher
- pip (Python package manager)

### 2. Anthropic API Key
- Sign up at [Anthropic Console](https://console.anthropic.com/)
- Create an API key from Account Settings
- You'll need credits/billing set up

### 3. Google Cloud Project (for Sheets API)
- A Google Cloud project with Sheets API enabled
- OAuth 2.0 credentials downloaded as `credentials.json`

## Installation

### Step 1: Clone or Download the Project

```bash
cd C:\Projects\trilogy
```

### Step 2: Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `google-auth` and related packages for Google Sheets API
- `anthropic` for Claude AI integration
- `pandas` for data processing
- `python-dotenv` for environment variable management

### Step 3: Set Up Google Sheets API Access

1. **Create a Google Cloud Project**:
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select an existing one

2. **Enable Google Sheets API**:
   - Navigate to "APIs & Services" > "Library"
   - Search for "Google Sheets API"
   - Click "Enable"

3. **Create OAuth 2.0 Credentials**:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Choose "Desktop app" as application type
   - Download the credentials JSON file
   - Rename it to `credentials.json`
   - Place it in the `C:\Projects\trilogy` directory

4. **Grant Access to Your Spreadsheet**:
   - The first time you run the app, it will open a browser window
   - Log in with your Google account
   - Grant permission to access your spreadsheets
   - The app will save a `token.pickle` file for future use

### Step 4: Configure Environment Variables

1. Copy the template file:
   ```bash
   copy .env.template .env
   ```

2. Edit `.env` and add your Anthropic API key:
   ```
   ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxxxxxxx
   ```

### Step 5: Update Spreadsheet ID (if needed)

If you're using a different Google Sheets file:

1. Open [main.py](main.py:263)
2. Update the `SPREADSHEET_ID` variable with your spreadsheet ID:
   ```python
   SPREADSHEET_ID = "your_spreadsheet_id_here"
   ```

The spreadsheet ID is found in the URL:
```
https://docs.google.com/spreadsheets/d/[SPREADSHEET_ID]/edit
```

## Google Sheets Setup

Your Google Sheets file should have these tabs:

### 1. Vendor Analysis Assessment
**Columns:**
- **A**: Vendor Name (your data)
- **B**: Department (will be populated by app)
- **C**: Annual Spend (your data, e.g., $50,000)
- **D**: Description (will be populated by app)
- **E**: Recommendation (will be populated by app: Terminate/Consolidate/Optimize)

**Note**: Row 1 should contain headers. Vendor data starts in row 2.

### 2. Top 3 Opportunities
**Columns:**
- **A**: (optional - numbering)
- **B**: Summary Title (will be populated by app)
- **C**: Explanation (will be populated by app)
- **D**: Est. Savings (will be populated by app)

### 3. Recommendations
This tab will contain the executive memo (starting at cell A1).

## Usage

### Running the Full Analysis

Simply run the main script:

```bash
python main.py
```

The application will:
1. Connect to Google Sheets and retrieve vendor data
2. Analyze each vendor using Claude AI (categorize, describe, recommend)
3. Update the "Vendor Analysis Assessment" tab with results
4. Identify top 3 strategic cost-saving opportunities
5. Update the "Top 3 Opportunities" tab
6. Generate and publish an executive memo to "Recommendations" tab
7. Create a methodology documentation file locally

### What to Expect

**Console Output:**
```
================================================================================
VENDOR SPEND ANALYSIS APPLICATION
================================================================================

Initializing Vendor Analysis Application...
✓ Application initialized successfully

================================================================================
VENDOR SPEND ANALYSIS - FULL EXECUTION
================================================================================

PART 1: VENDOR ANALYSIS
--------------------------------------------------------------------------------
✓ Retrieved 400 vendors from spreadsheet

Analyzing vendors (this may take a few minutes)...
Analyzing vendors 1 to 20...
Analyzing vendors 21 to 40...
...
✓ Analysis complete for 400 vendors

Analysis Summary:
  - Terminate: 45 vendors
  - Consolidate: 89 vendors
  - Optimize: 266 vendors

PART 2: STRATEGIC OPPORTUNITIES
--------------------------------------------------------------------------------
✓ Identified 3 strategic opportunities

Top 3 Opportunities:
  1. IT Tools Consolidation
     Savings: $125,000
     ...

PART 3: METHODOLOGY DOCUMENTATION
--------------------------------------------------------------------------------
✓ Methodology document created: Claude Methodology - 2026-01-22.txt

PART 4: EXECUTIVE MEMO
--------------------------------------------------------------------------------
✓ Executive memo generated
✓ Recommendations tab updated with executive memo

================================================================================
ANALYSIS COMPLETE
================================================================================
```

**Processing Time:**
- ~400 vendors typically takes 3-5 minutes
- Processing is done in batches of 20 vendors for efficiency

## Output Files

### 1. Google Sheets (Updated)
- **Vendor Analysis Assessment tab**: All columns B, D, E populated
- **Top 3 Opportunities tab**: Strategic opportunities with savings estimates
- **Recommendations tab**: Executive memo for CEO/CFO

### 2. Local File
- **Claude Methodology - [DATE].txt**: Complete methodology documentation
  - Process steps
  - Tools used
  - Quality assurance procedures
  - Execution log

## Application Architecture

### Module Overview

1. **google_sheets_client.py**
   - Handles OAuth authentication with Google
   - Reads vendor data from spreadsheet
   - Writes analysis results back to sheets
   - Batch update operations for efficiency

2. **vendor_analyzer.py**
   - Uses Claude AI to analyze vendors
   - Categorizes vendors into departments
   - Generates concise descriptions
   - Makes Terminate/Consolidate/Optimize recommendations
   - Processes in batches to manage API limits

3. **opportunity_finder.py**
   - Groups vendors by recommendation type
   - Identifies consolidation patterns
   - Calculates potential savings
   - Prioritizes top 3 opportunities using AI

4. **memo_generator.py**
   - Creates executive-level summaries
   - Uses professional memo format
   - Focuses on strategic value and ROI
   - Suitable for C-suite consumption

5. **methodology_writer.py**
   - Documents entire analysis process
   - Logs each execution step
   - Provides transparency and repeatability

6. **main.py**
   - Orchestrates the entire workflow
   - Coordinates all modules
   - Provides progress feedback
   - Error handling and reporting

### AI Analysis Approach

**Department Categorization:**
- AI researches each vendor's primary offering
- Matches to best-fit department from 17 categories
- Falls back to secondary services if no primary match
- Uses "Other" only as last resort

**Recommendation Logic:**
- **Terminate**: Low spend (<$5k), minimal value, redundant
- **Consolidate**: Multiple vendors with overlapping services
- **Optimize**: High spend (>$20k), renegotiation opportunity

**Savings Estimation:**
- Termination: 100% of spend (full elimination)
- Consolidation: 30-50% (redundancy + negotiation)
- Optimization: 15-25% (renegotiation + right-sizing)

## Customization

### Modifying Department Categories

Edit the `departments` list in [vendor_analyzer.py](vendor_analyzer.py:33):

```python
self.departments = [
    "IT/Software",
    "Marketing",
    # Add your custom categories here
]
```

### Adjusting Batch Size

Change batch size in [main.py](main.py:89) for API optimization:

```python
self.analyzed_vendors = self.vendor_analyzer.analyze_vendor_batch(
    self.vendors,
    batch_size=20  # Adjust this number
)
```

Smaller batches = slower but safer
Larger batches = faster but may hit token limits

### Changing AI Model

Update model in the analyzer files:

```python
model="claude-sonnet-4-5-20250929"  # Current model
# or
model="claude-opus-4-5-20251101"    # For higher quality (more expensive)
```

## Troubleshooting

### "ANTHROPIC_API_KEY not found"
- Ensure `.env` file exists in project directory
- Check that API key is properly formatted
- Verify no extra spaces or quotes

### "credentials.json not found"
- Download OAuth credentials from Google Cloud Console
- Rename file to exactly `credentials.json`
- Place in project root directory

### "No vendors found in spreadsheet"
- Check spreadsheet ID in `main.py`
- Verify tab name is exactly "Vendor Analysis Assessment"
- Ensure vendor data starts in row 2 (row 1 = headers)

### Google Sheets Authentication Issues
- Delete `token.pickle` file and re-authenticate
- Check that Sheets API is enabled in Google Cloud Console
- Verify you're using the correct Google account

### API Rate Limits
- Claude API: If you hit rate limits, increase delay in `vendor_analyzer.py`
- Google Sheets: Batch updates are already optimized

### Analysis Quality Issues
- Ensure vendor names are clear and recognizable
- Check that spend data is properly formatted ($XX,XXX or numeric)
- Review AI responses in console for debugging

## Cost Considerations

### Anthropic API Costs
- Model: Claude Sonnet 4.5
- Approximate cost for 400 vendors: $2-5
- Based on token usage for analysis and memo generation

### Cost Optimization Tips
1. Use batch processing (already implemented)
2. Process fewer vendors for testing
3. Use Haiku model for lower costs (modify model parameter)

## Security Best Practices

1. **Never commit credentials**:
   - `.env` file is gitignored
   - `credentials.json` should not be in version control
   - `token.pickle` is local only

2. **API Key Management**:
   - Rotate API keys periodically
   - Don't share keys in emails or chat

3. **Google Sheets Access**:
   - Only grant necessary permissions
   - Review OAuth scopes before approving

## Future Enhancements

Potential improvements for future versions:

1. **Automated Scheduling**: Run analysis quarterly via cron/Task Scheduler
2. **Contract Tracking**: Add contract end dates for renewal planning
3. **Usage Metrics**: Integrate usage data for better optimization
4. **Benchmarking**: Compare against industry standards
5. **ROI Tracking**: Monitor actual savings vs. projected
6. **Email Notifications**: Auto-send reports to stakeholders
7. **Dashboard**: Web interface for real-time tracking

## Support and Contribution

### Reporting Issues
- Document the error message
- Include relevant console output
- Check troubleshooting section first

### Enhancement Requests
- Describe the use case
- Explain expected behavior
- Provide examples if applicable

## License

This project is provided as-is for internal business use.

## Author

Created for VP of Operations - Vendor Spend Optimization Initiative

## Version History

- **v1.0** (2026-01-22): Initial release
  - Vendor categorization and analysis
  - Top 3 opportunities identification
  - Executive memo generation
  - Methodology documentation

---

**Questions?** Review this README, check the troubleshooting section, or examine the methodology documentation for detailed process information
