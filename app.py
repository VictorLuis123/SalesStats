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

# Open the sheet (by name)
#sheet = client.open("Balance").worksheet("Bycicle account")
sheet = client.open_by_url(
    "https://docs.google.com/spreadsheets/d/1algDyWSWfiwGUrOKem64e73DnhxoZICRFlZs0BRnRk8/edit?gid=1994769773#gid=1994769773"
).worksheet("Arroz(1kg)_P")

if __name__ == "__main__":
    # Read all data
    data = sheet.get_all_values()

    print(type(data[1][4]))
    arr = data[1][4].split('/')
    print(arr)
    # Print data
    #for row in data:
    #    print(row)

    #I will make a dictionary that will associate every day of January 2026 with 
    #its profit
    daily_profit={}
    for day in range(1, 32):
        daily_profit[day] = 0


    for row in data:
        try:
            pcs = int(row[1])
        except (ValueError, TypeError, IndexError) as e:
            print(f"Error convirtiendo pcs a int: {e}")
            print(f"Valor problemático: {row[1] if len(row) > 1 else 'Fila incompleta'}")
            continue
        
        if pcs < 0:
            arr=(row[4].split('/'))
            day = int(arr[1])
            month = int(arr[0])
            year = int(arr[2])

            if year == 2026 and month == 1:
                daily_profit[day]+= abs(pcs)*80 # This is hardcoded, change later


    #print(daily_profit)
    for key,value in daily_profit.items():
        print(f"{key} : {value}")


    days = sorted(daily_profit.keys())
    print(days)
    profit = [daily_profit[d] for d in days]
    print(profit)

    import matplotlib.pyplot as plt
    import mplcursors
    from matplotlib.ticker import MultipleLocator

    fig, ax = plt.subplots()

    bars = ax.bar(days, profit)
    ax.axhline(0)

    ax.set_xlabel("Day")
    ax.set_ylabel("Profit")
    ax.set_title("Daily Profit")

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