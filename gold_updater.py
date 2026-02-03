import requests
import smartsheet
import os

# --- CONFIGURATION ---
# ENSURE YOUR KEYS ARE INSIDE THE QUOTES BELOW
METALS_API_KEY = "7H2CZBWXJ7O0KEX62WNS376X62WNS"
SMARTSHEET_TOKEN = "4cWqOpg9dbIgej18KDfzfjwWe6gGe1jg8OIZn"

# YOUR SPECIFIC IDS
SHEET_ID = 7838300551204740      # <--- REPLACE WITH YOUR REAL SHEET ID
COLUMN_ID = 2215738457411460     # Your specific column ID

def get_gold_price():
    """Fetches the specific London PM Fix (Yesterday's value)"""
    try:
        url = "https://api.metals.dev/v1/latest"
        params = {"api_key": METALS_API_KEY, "currency": "USD", "unit": "toz"}
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        # Get London PM Fix
        price = data.get("metals", {}).get("lbma_gold_pm")
        return price
    except Exception as e:
        print(f"Error fetching gold price: {e}")
        return None

def update_first_row(price):
    """Updates the first row of the sheet with the new price"""
    try:
        ss_client = smartsheet.Smartsheet(SMARTSHEET_TOKEN)
        
        # Get the sheet to find the first row ID
        sheet = ss_client.Sheets.get_sheet(SHEET_ID, page_size=1, page=1)
        
        if not sheet.rows:
            print("Error: Sheet is empty.")
            return

        first_row_id = sheet.rows[0].id

        # Build the cell update
        new_cell = smartsheet.models.Cell()
        new_cell.column_id = COLUMN_ID
        new_cell.value = price
        new_cell.strict = False
        
        # Build the row update
        row_update = smartsheet.models.Row()
        row_update.id = first_row_id
        row_update.cells.append(new_cell)
        
        # Send update
        ss_client.Sheets.update_rows(SHEET_ID, [row_update])
        print(f"Success! Updated row {first_row_id} with ${price}")
        
    except Exception as e:
        print(f"Error updating Smartsheet: {e}")

# --- EXECUTION ---
if __name__ == "__main__":
    print("Starting script...")
    price = get_gold_price()
    if price:
        update_first_row(price)
    else:
        print("No price found.")
