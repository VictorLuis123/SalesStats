import gspread
from google.oauth2.service_account import Credentials

# Path to your service account JSON
CREDENTIALS_FILE = "glowing-arcadia-485521-k3-7ef2080db84e.json"

# Scopes needed
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

# Authenticate
creds = Credentials.from_service_account_file(
    CREDENTIALS_FILE,
    scopes=SCOPES
)

client = gspread.authorize(creds)

def sync_config(spreadsheet, config_ws_name="Prices0226"):
    config_ws = spreadsheet.worksheet(config_ws_name)

    # Read existing config
    rows = config_ws.get_all_records()
    print(type(rows[0][' Sheet GID ']))
    #config_by_gid = {int(r[' Sheet GID ']): r for r in rows}
    config_by_gid = {int(r[' Sheet GID ']): r for r in rows if r[' Sheet GID ']}
    
    # Get actual worksheets
    worksheets = spreadsheet.worksheets()

    updates = []
    seen_gids = set()

    for ws in worksheets:
        gid = ws.id
        name = ws.title
        seen_gids.add(gid)

        if name[-1]!='P':
            continue
        if gid not in config_by_gid:
            # New sheet → add row
            updates.append([gid, name, ""])
        else:
            # Name changed → update name
            if config_by_gid[gid]["Sheet Name"] != name:
                row_idx = rows.index(config_by_gid[gid]) + 2
                config_ws.update(
                    range_name=f"B{row_idx}",
                    values=[[name]]
                )


    # Append new rows if needed
    if updates:
        config_ws.append_rows(updates)

    # Optional: warn about deleted sheets
    deleted = set(config_by_gid.keys()) - seen_gids
    if deleted:
        print("Warning: config entries for deleted sheets:", deleted)

if  __name__ == "__main__":
    print("HIIIII")
    SHEET_ID = "1algDyWSWfiwGUrOKem64e73DnhxoZICRFlZs0BRnRk8"
    sh = client.open_by_key(SHEET_ID)
    sync_config(sh,"Prices0226")
