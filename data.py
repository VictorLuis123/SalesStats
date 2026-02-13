import gspread
from google.oauth2.service_account import Credentials
from collections import deque

# ===== CONFIG =====
CREDENTIALS_FILE = "glowing-arcadia-485521-k3-7ef2080db84e.json"
SHEET_ID = "1algDyWSWfiwGUrOKem64e73DnhxoZICRFlZs0BRnRk8"

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

NORMAL_SELL = "NORMAL_SELL"
LOST = "LOST"
GIFT = "GIFT"


# ===== AUTH =====
def get_client():
    creds = Credentials.from_service_account_file(
        CREDENTIALS_FILE,
        scopes=SCOPES
    )
    return gspread.authorize(creds)
#I put client and ss here in order not to make multiple innecessary  connections
client = get_client()
ss = client.open_by_key(SHEET_ID)

# ===== CORE LOGIC =====
def single_worksheet_stats(ws, gid_to_profit, gid_to_selling_price,
                           year=2026, month=1, count_gifts=True):

    daily_profit = {day: 0 for day in range(1, 32)}
    data = ws.get_all_records()

    q = deque()
    # each element: [units, entry_price, selling_price]

    for row in data:

        # --- Parse date ---
        try:
            m, d, y = map(int, row["Date"].split("/"))
        except Exception:
            continue

        # --- Parse change ---
        try:
            pcs = int(row["Change"])
        except Exception:
            continue
        print(f"Llega aqui {pcs}")
        # =============================
        # ADD STOCK
        # =============================
        if pcs >= 0:
            try:
                entry_price = int(row["Entry Price"])
                selling_price = int(row["Selling Price"])
            except Exception:
                continue
            
            q.append([pcs, entry_price, selling_price])
            continue

        # =============================
        # REMOVE STOCK (SALE / LOSS / GIFT)
        # =============================

        units_to_remove = abs(pcs)

        while units_to_remove > 0 and q:
            print(f"hey {q[0]}")
            batch_units, entry_price, selling_price = q[0]

            used_units = min(batch_units, units_to_remove)

            unit_profit = selling_price - entry_price

            # --- Profit calculation ---
            if y == year and m == month:
                if row["Status"] == NORMAL_SELL:
                    if row["Special Price"]:
                        special_price = int(row["Special Price"])
                        daily_profit[d] += used_units * (special_price - entry_price)
                    else:
                        daily_profit[d] += used_units * unit_profit

                elif row["Status"] == LOST:
                    daily_profit[d] -= used_units * selling_price

                elif row["Status"] == GIFT and count_gifts:
                    daily_profit[d] -= used_units * selling_price

            # --- Update batch ---
            q[0][0] -= used_units
            units_to_remove -= used_units

            if q[0][0] == 0:
                q.popleft()

        # Optional safety warning
        if units_to_remove > 0:
            print("Warning: Selling more units than available stock")

    return daily_profit



def load_global_profit(year=2026, month=1):
    #client = get_client()
    #ss = client.open_by_key(SHEET_ID)

    product_sheets = [
        ws for ws in ss.worksheets()
        if ws.title.endswith("P")
        #if ws.title=="Leche condensada(500 cup)_P"
    ]
    #print(f"holaaa {len(product_sheets)}")

    month_str = str(month)
    if len(month_str) == 1:
        month_str = "0" + month_str

    #price_worksheet_title represents the name of the worksheet that stores
    # the prices for the given month and year
    price_worksheet_title = month_str + str(year)[-2:]
    price_worksheet_title = "Prices" + price_worksheet_title


    config_ws = ss.worksheet(price_worksheet_title)
    rows = config_ws.get_all_records()

    gid_to_profit = {row[" Sheet GID "]: row["Unit Profit"] for row in rows}
    gid_to_selling_price = {row[" Sheet GID "]: row["Selling Price"] for row in rows}

    global_profit = {day: 0 for day in range(1, 32)}

    for ws in product_sheets:
        dp = single_worksheet_stats(
            ws,
            gid_to_profit,
            gid_to_selling_price,
            year,
            month
        )
        for day in global_profit:
            global_profit[day] += dp[day]

    days = list(global_profit.keys())
    profit = [global_profit[d] for d in days]

    return days, profit

def load_expenses(year=2026, month=1):
    """
    This function computes the expenses of every day of a given
    month of a year
    """
    expenses_sheet = ss.worksheet('Expenses')
    
    rows = expenses_sheet.get_all_records()
    expenses_dict = {day: 0 for day in range(1, 32)}

    for row in rows:
        try:
            m, d, y = map(int, row["Date"].split("/"))
        except Exception:
            continue
        if(m == month and row[' Expenses ']!=''):
            x = int(row[' Expenses '])
            expenses_dict[d] += x

    days = list(expenses_dict.keys())
    expense = [expenses_dict[d] for d in days]

    return days, expense