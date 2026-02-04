import requests
import smartsheet
import os

# --- CONFIGURATION ---
METALS_API_KEY = "7H2CZBWXJ7O0KEX62WNS376X62WNS"
SMARTSHEET_TOKEN = "4cWqOpg9dbIgej18KDfzfjwWe6gGe1jg8OIZn"

SHEET_ID = 7838300551204740       # <--- REPLACE WITH YOUR SHEET ID
COLUMN_NAME = "Today's Gold Lock"        # <--- TYPE THE EXACT COLUMN HEADER NAME HERE

def get_gold_price():
    # Fetch logic (unchanged)
    url = "https://api.metals.dev/v1/latest"
    params = {"api_key": METALS_API_KEY, "currency": "USD", "unit": "toz"}
    response = requests.get(url, params=params)
    data = response.json()
    price = data.get("metals", {}).get("lbma_gold_pm")
    return price

def update_by_column_name(price):
    print(f"Attempting to update column '{COLUMN_NAME}' with ${price}...")
    
    try:
        ss_client = smartsheet.Smartsheet(SMARTSHEET_TOKEN)
        ss_client.errors_as_exceptions(True)
        
        # 1. Get Sheet and Columns
        sheet = ss_client.Sheets.get_sheet(SHEET_ID, page_size=1, page=1)
        if not sheet.rows:
            print("ERROR: Sheet is empty.")
            return

        # 2. Find the Column ID automatically by Name
        # We loop through all columns to find the one that matches COLUMN_NAME
        target_col_id = None
        for col in sheet.columns:
            if col.title == COLUMN_NAME:
                target_col_id = col.id
                break
        
        if target_col_id is None:
            print(f"ERROR: Could not find a column named '{COLUMN_NAME}'. Check your spelling!")
            return

        # 3. Build Update
        new_cell = smartsheet.models.Cell()
        new_cell.column_id = target_col_id
        new_cell.value = price
        new_cell.strict = False
        
        row_update = smartsheet.models.Row()
        row_update.id = sheet.rows[0].id
        row_update.cells.append(new_cell)
        
        # 4. Send
        ss_client.Sheets.update_rows(SHEET_ID, [row_update])
        print(f"SUCCESS: Updated '{COLUMN_NAME}' with ${price}")

    except Exception as e:
        print(f"UPDATE FAILED: {e}")

if __name__ == "__main__":
    price = get_gold_price()
    if price:
        update_by_column_name(price)
    else:
        print("Price was empty. No update sent.")
