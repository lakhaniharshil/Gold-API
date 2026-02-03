import requests
import smartsheet

# --- CONFIGURATION ---
# 1. Paste your API keys here
METALS_API_KEY = "7H2CZBWXJ7O0KEX62WNS376X62WNS"
SMARTSHEET_TOKEN = "4cWqOpg9dbIgej18KDfzfjwWe6gGe1jg8OIZn"

# 2. Paste your Sheet ID here (The one you found earlier)
SHEET_ID = 7838300551204740  # <--- REPLACE THIS WITH YOUR SHEET ID

# 3. Your specific Column ID (Already filled in)
COLUMN_ID = 2215738457411460

def get_gold_price():
    """Fetches the specific London PM Fix (Yesterday's, if run at 8:30 AM EST)"""
    try:
        url = "https://api.metals.dev/v1/latest"
        params = {"api_key": METALS_API_KEY, "currency": "USD", "unit": "toz"}
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        # TARGET SPECIFICALLY THE LONDON PM FIX
        # This key 'lbma_gold_pm' is the official London PM Fix
        price = data.get("metals", {}).get("lbma_gold_pm")
        
        return price
    except Exception as e:
        print(f"Error fetching gold price: {e}")
        return None

def update_first_row(price):
    """Updates the first row of the sheet with the new price"""
    try:
        ss_client = smartsheet.Smartsheet(SMARTSHEET_TOKEN)
        
        # 1. Get the sheet (only need the first row to get its ID)
        sheet = ss_client.Sheets.get_sheet(SHEET_ID, page_size=1, page=1)
        
        if not sheet.rows:
            print("Error: The sheet is empty. Please add a blank row in Smartsheet first.")
            return

        # 2. Get the ID of the very first row
        first_row_id = sheet.rows[0].id

        # 3. Prepare the cell update
        new_cell = smartsheet.models.Cell()
