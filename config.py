"""
Configuration file for Vendor Spend Analysis Application
Edit these settings to customize the application behavior
"""

# Google Sheets Configuration
SPREADSHEET_ID = "1SQounNttfOm0qFavdrWlMKlL0n-YAiZs8413oclGPvw"

# Sheet tab names (update if your tabs have different names)
VENDOR_ANALYSIS_TAB = "Vendor Analysis Assessment"
TOP_OPPORTUNITIES_TAB = "Top 3 Opportunities"
RECOMMENDATIONS_TAB = "Recommendations"

# Analysis Configuration
VENDOR_BATCH_SIZE = 20  # Number of vendors to analyze per API call
TOP_OPPORTUNITIES_COUNT = 3  # Number of top opportunities to identify

# AI Model Configuration
AI_MODEL = "claude-sonnet-4-5-20250929"  # Options: claude-sonnet-4-5-20250929, claude-opus-4-5-20251101

# Department Categories
DEPARTMENT_CATEGORIES = [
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

# Spend Thresholds (in dollars)
LOW_SPEND_THRESHOLD = 5000  # Vendors below this are termination candidates
HIGH_SPEND_THRESHOLD = 20000  # Vendors above this are optimization targets

# Savings Estimation Percentages
TERMINATION_SAVINGS_PERCENTAGE = 1.00  # 100%
CONSOLIDATION_SAVINGS_PERCENTAGE_MIN = 0.30  # 30%
CONSOLIDATION_SAVINGS_PERCENTAGE_MAX = 0.50  # 50%
OPTIMIZATION_SAVINGS_PERCENTAGE_MIN = 0.15  # 15%
OPTIMIZATION_SAVINGS_PERCENTAGE_MAX = 0.25  # 25%
