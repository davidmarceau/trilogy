# Quick Start Guide

Get up and running with the Vendor Spend Analysis Application in 5 minutes.

## Prerequisites Checklist

- [ ] Python 3.8+ installed
- [ ] Anthropic API key (from console.anthropic.com)
- [ ] Google Cloud credentials for Sheets API
- [ ] Google Sheets file with vendor data

## 5-Minute Setup

### 1. Install Dependencies (1 minute)

```bash
cd C:\Projects\trilogy
pip install -r requirements.txt
```

### 2. Set Up API Keys (2 minutes)

**Anthropic API:**
```bash
copy .env.template .env
```
Then edit `.env` and add your API key:
```
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

**Google Sheets API:**
1. Download `credentials.json` from Google Cloud Console
2. Place it in `C:\Projects\trilogy\`

### 3. Configure Spreadsheet (1 minute)

Edit [config.py](config.py) and update:
```python
SPREADSHEET_ID = "your_spreadsheet_id_here"
```

Find your ID in the URL:
```
https://docs.google.com/spreadsheets/d/YOUR_ID_HERE/edit
```

### 4. Run the Analysis (1 minute to start)

```bash
python main.py
```

First run will open a browser for Google authentication. Grant access.

## What Happens Next

The app will:
1. Read ~400 vendors from your Google Sheet
2. Analyze each one with AI (3-5 minutes for 400 vendors)
3. Write results back to Google Sheets
4. Generate Top 3 opportunities
5. Create executive memo
6. Save methodology document

## Verify Success

After completion, check:

- [ ] Google Sheets "Vendor Analysis Assessment" tab has Departments, Descriptions, and Recommendations
- [ ] "Top 3 Opportunities" tab shows 3 strategic opportunities with savings
- [ ] "Recommendations" tab contains executive memo
- [ ] Local file created: `Claude Methodology - [DATE].txt`

## Common Issues

**"ANTHROPIC_API_KEY not found"**
→ Check .env file exists and has correct format

**"credentials.json not found"**
→ Download from Google Cloud Console and place in project folder

**"No vendors found"**
→ Verify spreadsheet ID and tab name "Vendor Analysis Assessment"

## Next Steps

1. Review the executive memo in Google Sheets
2. Share results with CEO/CFO
3. Implement recommended changes
4. Re-run quarterly for ongoing optimization

## Need Help?

See [README.md](README.md) for detailed documentation and troubleshooting.
