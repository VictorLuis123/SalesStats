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
#Implement the NO_PROFIT part now, because it does not need any more data
def singleWorksheetStats(work_sheet):
    NO_PROFIT="NO_PROFIT"
    NORMAL_SELL="NORMAL_SELL"

    data = work_sheet.get_all_values()

    daily_profit={}
    for day in range(1, 32):
        daily_profit[day] = 0


    for row in data:
        try:
            pcs = int(row[1])
        except (ValueError, TypeError, IndexError) as e:
            continue
        
        if pcs < 0:
            arr=(row[4].split('/'))
            day = int(arr[1])
            month = int(arr[0])
            year = int(arr[2])
            unit_profit = int(gid_to_profit[work_sheet.id])

            if year == 2026 and month == 1:
                if row[5] == NORMAL_SELL:
                    daily_profit[day]+= abs(pcs)*unit_profit 

    days = sorted(daily_profit.keys())
    profit = [daily_profit[d] for d in days]
    
    import matplotlib.pyplot as plt
    import mplcursors
    from matplotlib.ticker import MultipleLocator

    fig, ax = plt.subplots()

    bars = ax.bar(days, profit)
    ax.axhline(0)

    ax.set_xlabel("Day")
    ax.set_ylabel("Profit")
    ax.set_title(work_sheet.title)

    ax.set_xticks(days)
    labels = [str(d) if int(d) % 5 == 0 else "" for d in days]
    ax.set_xticklabels(labels, rotation=45)

    ax.yaxis.set_major_locator(MultipleLocator(250))

    # 🔹 Enable hover
    cursor = mplcursors.cursor(bars, hover=True)

    @cursor.connect("add")
    def on_add(sel):
        day = days[sel.index]
        value = profit[sel.index]
        sel.annotation.set_text(f"Day: {day}\nProfit: {value}")

    plt.tight_layout()
    plt.show()


if __name__ == '__main__':
    client = gspread.authorize(creds)
    SHEET_ID = "1algDyWSWfiwGUrOKem64e73DnhxoZICRFlZs0BRnRk8"
    spread_sheet = client.open_by_key(SHEET_ID)

    #worksheet_names contains the names of the worksheets that represent products
    worksheet_names = [
        ws.title for ws in spread_sheet.worksheets()
        if ws.title[-1] == 'P' 
    ]

    #sheets_list is a list of all the worksheets that represent products
    sheets_list = [spread_sheet.worksheet(ws_name) for ws_name in worksheet_names]

    #Hacer un diccionario de id:profit
    config_ws = spread_sheet.worksheet("Config")
    rows = config_ws.get_all_records()

    gid_to_profit = {
        row[" Sheet GID "]: row["Unit Profit"]
        for row in rows
    }

    arroz_sheet=spread_sheet.worksheet("Arroz(1kg)_P")
    singleWorksheetStats(arroz_sheet)
    #Iterar las work_sheets y ejecutar la funcion para ver los profits diarios por
    #productos
    #for work_sheet in sheets_list:
    #    singleWorksheetStats(work_sheet)
        