"""
Google Sheets API Client Module
Handles all interactions with Google Sheets for vendor analysis
"""

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import os
import pickle

# If modifying these scopes, delete the token.pickle file
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']


class GoogleSheetsClient:
    """Client for interacting with Google Sheets API"""

    def __init__(self, spreadsheet_id):
        """
        Initialize the Google Sheets client

        Args:
            spreadsheet_id: The ID of the Google Spreadsheet
        """
        self.spreadsheet_id = spreadsheet_id
        self.service = None
        self.authenticate()

    def authenticate(self):
        """Authenticate with Google Sheets API using OAuth2"""
        creds = None

        # Token file stores the user's access and refresh tokens
        if os.path.exists('token.pickle'):
            with open('token.pickle', 'rb') as token:
                creds = pickle.load(token)

        # If there are no valid credentials, let the user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists('credentials.json'):
                    raise FileNotFoundError(
                        "credentials.json not found. Please download it from Google Cloud Console."
                    )
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', SCOPES)
                creds = flow.run_local_server(port=0)

            # Save credentials for next run
            with open('token.pickle', 'wb') as token:
                pickle.dump(creds, token)

        self.service = build('sheets', 'v4', credentials=creds)

    def read_range(self, range_name):
        """
        Read data from a specific range in the spreadsheet

        Args:
            range_name: A1 notation range (e.g., 'Sheet1!A1:D100')

        Returns:
            List of rows with cell values
        """
        try:
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range=range_name
            ).execute()
            return result.get('values', [])
        except HttpError as error:
            print(f"An error occurred: {error}")
            return []

    def write_range(self, range_name, values):
        """
        Write data to a specific range in the spreadsheet

        Args:
            range_name: A1 notation range (e.g., 'Sheet1!A1:D100')
            values: 2D list of values to write

        Returns:
            Update response from API
        """
        try:
            body = {'values': values}
            result = self.service.spreadsheets().values().update(
                spreadsheetId=self.spreadsheet_id,
                range=range_name,
                valueInputOption='RAW',
                body=body
            ).execute()
            print(f"{result.get('updatedCells')} cells updated.")
            return result
        except HttpError as error:
            print(f"An error occurred: {error}")
            return None

    def batch_update(self, data):
        """
        Batch update multiple ranges at once

        Args:
            data: List of dictionaries with 'range' and 'values' keys

        Returns:
            Batch update response from API
        """
        import time
        # Process in smaller chunks to avoid connection timeouts
        chunk_size = 100  # Process 100 cell updates at a time
        total_updated = 0

        for i in range(0, len(data), chunk_size):
            chunk = data[i:i + chunk_size]
            try:
                body = {'data': chunk, 'valueInputOption': 'RAW'}
                result = self.service.spreadsheets().values().batchUpdate(
                    spreadsheetId=self.spreadsheet_id,
                    body=body
                ).execute()
                cells_updated = result.get('totalUpdatedCells', 0)
                total_updated += cells_updated
                print(f"Updated {cells_updated} cells (batch {i//chunk_size + 1})")

                # Small delay between batches to avoid rate limits
                if i + chunk_size < len(data):
                    time.sleep(0.5)

            except HttpError as error:
                print(f"An error occurred in batch {i//chunk_size + 1}: {error}")

        print(f"Total: {total_updated} cells updated.")
        return {'totalUpdatedCells': total_updated}

    def get_all_vendors(self, sheet_name='Vendor Analysis Assessment'):
        """
        Get all vendor data from the analysis sheet

        Args:
            sheet_name: Name of the sheet to read from

        Returns:
            List of vendor dictionaries
        """
        range_name = f"{sheet_name}!A2:E"  # Assuming row 1 is headers
        rows = self.read_range(range_name)

        vendors = []
        for i, row in enumerate(rows):
            vendor = {
                'row_number': i + 2,  # +2 because we start at row 2
                'name': row[0] if len(row) > 0 else '',
                'department': row[1] if len(row) > 1 else '',
                'annual_spend': row[2] if len(row) > 2 else '',
                'description': row[3] if len(row) > 3 else '',
                'recommendation': row[4] if len(row) > 4 else ''
            }
            vendors.append(vendor)

        return vendors

    def update_vendor_analysis(self, vendors, sheet_name='Vendor Analysis Assessment'):
        """
        Update vendor analysis with departments, descriptions, and recommendations

        Args:
            vendors: List of vendor dictionaries with updated fields
            sheet_name: Name of the sheet to update
        """
        # Prepare batch update data
        updates = []

        for vendor in vendors:
            row_num = vendor['row_number']

            # Update Department (Column B)
            if vendor.get('department'):
                updates.append({
                    'range': f"{sheet_name}!B{row_num}",
                    'values': [[vendor['department']]]
                })

            # Update Description (Column D)
            if vendor.get('description'):
                updates.append({
                    'range': f"{sheet_name}!D{row_num}",
                    'values': [[vendor['description']]]
                })

            # Update Recommendation (Column E)
            if vendor.get('recommendation'):
                updates.append({
                    'range': f"{sheet_name}!E{row_num}",
                    'values': [[vendor['recommendation']]]
                })

        # Execute batch update
        if updates:
            self.batch_update(updates)

    def write_top_opportunities(self, opportunities, sheet_name='Top 3 Opportunities'):
        """
        Write top 3 opportunities to the designated sheet

        Args:
            opportunities: List of opportunity dictionaries
            sheet_name: Name of the sheet to write to
        """
        # Prepare data starting from row 2 (assuming row 1 is headers)
        updates = []

        for i, opp in enumerate(opportunities[:3]):  # Only top 3
            row_num = i + 2

            # Column B: Summary Title
            if opp.get('title'):
                updates.append({
                    'range': f"{sheet_name}!B{row_num}",
                    'values': [[opp['title']]]
                })

            # Column C: Explanation
            if opp.get('explanation'):
                updates.append({
                    'range': f"{sheet_name}!C{row_num}",
                    'values': [[opp['explanation']]]
                })

            # Column D: Est. Savings
            if opp.get('est_savings'):
                updates.append({
                    'range': f"{sheet_name}!D{row_num}",
                    'values': [[opp['est_savings']]]
                })

        # Execute batch update
        if updates:
            self.batch_update(updates)

    def write_executive_memo(self, memo_text, sheet_name='Recommendations'):
        """
        Write executive memo to the recommendations sheet

        Args:
            memo_text: The formatted memo text
            sheet_name: Name of the sheet to write to
        """
        # Write memo starting at A1
        self.write_range(f"{sheet_name}!A1", [[memo_text]])
