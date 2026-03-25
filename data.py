import gspread
from google.oauth2.service_account import Credentials
from collections import deque

print("Entreeee")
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

#Here I store all the worksheets in a dictionary
worksheets_dict= {ws.title : ws for ws in ss.worksheets()}

# ===== CORE LOGIC =====

def delivery_profits(ws_name = "Bycicle account", year = 2026, month = 1):
    #ws = ss.worksheet(ws_name)
    ws = worksheets_dict[ws_name]
    data = ws.get_all_records()
    
    earnings_dict = { day : 0 for day in range(1,32) }

    for row in data:
        try:
            m, d, y = map(int, row["Date"].split("/"))
        except Exception:
            continue

        if y == year and m == month and int(row["Change"])>0:
            earnings_dict[d] += int(row["Change"])
    
    return earnings_dict
    

    

def single_worksheet_stats(ws, year=2026, month=1, count_gifts=True):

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
                    daily_profit[d] -= used_units * entry_price

                elif row["Status"] == GIFT and count_gifts:
                    daily_profit[d] -= used_units * entry_price

            # --- Update batch ---
            q[0][0] -= used_units
            units_to_remove -= used_units

            if q[0][0] == 0:
                q.popleft()

        # Optional safety warning
        if units_to_remove > 0:
            print("Warning: Selling more units than available stock")

    return daily_profit

def load_expenses(year=2026, month=1, sheet_name ='Expenses', column_name=' Expenses ',factor = 1):
    """
    This function computes the value of a product(or expenses)
    that do not require stock
    
    year: the year we are interested on
    month: the month we are interested on
    sheet_name: Name of the sheet we are working on
    column_name: Name of the column that stores the unities sold (or expenses)
    factor: price of a single product (or 1 if is the expenses)
    """

    #expenses_sheet = ss.worksheet(sheet_name)
    expenses_sheet = worksheets_dict[sheet_name]
    
    rows = expenses_sheet.get_all_records()
    expenses_dict = {day: 0 for day in range(1, 32)}

    for row in rows:
        try:
            m, d, y = map(int, row["Date"].split("/"))
        except Exception:
            continue
        if(y == year and m == month and row[column_name]!=''):

            x = int(row[column_name])
            
            expenses_dict[d] += x*factor


    days = list(expenses_dict.keys())
    expense = [expenses_dict[d] for d in days]

    return expenses_dict
    
def load_global_profit(year=2026, month=1):
    #client = get_client()
    #ss = client.open_by_key(SHEET_ID)

    product_sheets = [
        ws for ws in worksheets_dict.values()
        if ws.title.endswith("P")
    ]
  
    
    global_profit = {day: 0 for day in range(1, 32)}
    for ws in product_sheets:
        dp = single_worksheet_stats(
            ws,
            year,
            month
        )
        for day in global_profit:
            global_profit[day] += dp[day]
        """
        delivery_earnings_dict = delivery_profits()
        
        for day in global_profit:
            global_profit[day] += delivery_earnings_dict[day]
        """

    days = list(global_profit.keys())
    profit = [0 for _ in range(0,32)]
    for d in range(1,31):
        profit[d]+=global_profit[d]    
    
    ice_profit_dict = load_expenses(year=year, month = month, sheet_name="Hielos", column_name='Sells', factor= 50)
    for i in ice_profit_dict:
        global_profit[i]+=ice_profit_dict[i]
        #print(f"{i} : {ice_profit_dict[i]}")

    delivery_profits_dict = delivery_profits(year = year, month = month)
    for day in delivery_profits_dict:
        global_profit[day]+=delivery_profits_dict[day]
        print(f"{day}: {delivery_profits_dict[day]}")
    
    return global_profit
    #return days, profit