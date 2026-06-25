from collections import deque

NORMAL_SELL = "NORMAL_SELL"
LOST = "LOST"
GIFT = "GIFT"


def compute_fifo_profit(rows: list[dict], year: int, month: int, count_gifts: bool = True) -> dict[int, float]:
    daily_profit = {day: 0 for day in range(1, 32)}
    q: deque = deque()

    for row in rows:
        try:
            m, d, y = map(int, row["Date"].split("/"))
        except Exception:
            continue

        try:
            pcs = int(row["Change"])
        except Exception:
            continue

        if pcs >= 0:
            try:
                entry_price = int(row["Entry Price"])
                selling_price = int(row["Selling Price"])
            except Exception:
                continue
            q.append([pcs, entry_price, selling_price])
            continue

        units_to_remove = abs(pcs)
        while units_to_remove > 0 and q:
            batch_units, entry_price, selling_price = q[0]
            used_units = min(batch_units, units_to_remove)
            unit_profit = selling_price - entry_price

            if y == year and m == month:
                if row["Status"] == NORMAL_SELL:
                    if row.get("Special Price"):
                        special_price = int(row["Special Price"])
                        daily_profit[d] += used_units * (special_price - entry_price)
                    else:
                        daily_profit[d] += used_units * unit_profit
                elif row["Status"] == LOST:
                    daily_profit[d] -= used_units * entry_price
                elif row["Status"] == GIFT and count_gifts:
                    daily_profit[d] -= used_units * entry_price

            q[0][0] -= used_units
            units_to_remove -= used_units
            if q[0][0] == 0:
                q.popleft()

    return daily_profit


def compute_expenses(rows: list[dict], year: int, month: int, column_name: str, factor: int = 1) -> dict[int, float]:
    expenses_dict = {day: 0 for day in range(1, 32)}
    for row in rows:
        try:
            m, d, y = map(int, row["Date"].split("/"))
        except Exception:
            continue
        if y == year and m == month and row.get(column_name, "") != "":
            expenses_dict[d] += int(row[column_name]) * factor
    return expenses_dict


def compute_delivery_profits(rows: list[dict], year: int, month: int) -> dict[int, float]:
    earnings_dict = {day: 0 for day in range(1, 32)}
    for row in rows:
        try:
            m, d, y = map(int, row["Date"].split("/"))
        except Exception:
            continue
        if y == year and m == month and int(row.get("Change", 0)) > 0:
            earnings_dict[d] += int(row["Change"])
    return earnings_dict
