import gspread
from google.oauth2.service_account import Credentials

import matplotlib.pyplot as plt
import mplcursors
from matplotlib.ticker import MultipleLocator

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

def showBarGraph(days, profit, title):
    """
    Shows bar graph 
    """
    fig, ax = plt.subplots()

    bars = ax.bar(days, profit)
    ax.axhline(0)

    ax.set_xlabel("Day")
    ax.set_ylabel("Profit")
    ax.set_title(title)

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

def showBarGraphInStreamlit(days, profit, title):
    """"
    Creates a Bar graph for showing it in Streamlit
    """
    fig, ax = plt.subplots()

    bars = ax.bar(days, profit)
    ax.axhline(0)

    ax.set_xlabel("Day")
    ax.set_ylabel("Profit")
    ax.set_title(title)

    ax.set_xticks(days)
    labels = [str(d) if int(d) % 5 == 0 else "" for d in days]
    ax.set_xticklabels(labels, rotation=45)

    ax.yaxis.set_major_locator(MultipleLocator(250))

    plt.tight_layout()
    return fig


#Implement the NO_PROFIT part now, because it does not need any more data
def singleWorksheetStats(work_sheet, count_gifts=True):
    NO_PROFIT="NO_PROFIT"
    NORMAL_SELL="NORMAL_SELL"
    LOST="LOST"
    GIFT="GIFT"

    data = work_sheet.get_all_records()

    daily_profit={}
    for day in range(1, 32):
        daily_profit[day] = 0


    for row in data:
        try:
            pcs = int(row['Change'])
        except (ValueError, TypeError, IndexError) as e:
            continue
        
        if pcs < 0:
            arr=(row['Date'].split('/'))
            day = int(arr[1])
            month = int(arr[0])
            year = int(arr[2])
            unit_profit = int(gid_to_profit[work_sheet.id])
            unit_selling_price = int(gid_to_selling_price[work_sheet.id])

            if year == 2026 and month == 1:
                if row['Status'] == NORMAL_SELL:
                    daily_profit[day]+= abs(pcs)*unit_profit
                elif row['Status'] == LOST:
                    daily_profit[day]-= abs(pcs)*unit_selling_price
                elif row['Status'] == GIFT and count_gifts== True:
                    daily_profit[day]-= abs(pcs)*unit_selling_price
                    

    days = sorted(daily_profit.keys())
    profit = [daily_profit[d] for d in days]

    for i in range(len(global_profit)):
        global_profit[i] += profit[i]

    #showBarGraph(days, profit, f"{work_sheet.title} Profit")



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
    #Dictionary of id:sellling price
    gid_to_selling_price = {
        row[" Sheet GID "]: row["Selling Price"]
        for row in rows
    }


    #Global Earnings
    global_days=[0]*31
    for i in range(len(global_days)):
        global_days[i]=i+1

    global_profit = [0]*31
    
    #Iterar las work_sheets y ejecutar la funcion para ver los profits diarios por
    #productos
    for work_sheet in sheets_list:
        singleWorksheetStats(work_sheet)
    total = 0
    for x in global_profit:
        total+=x
    
    print(total)
    
    showBarGraph(global_days, global_profit, "Global Profit")

 
 