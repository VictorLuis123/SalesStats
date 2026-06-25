import logging

from core.fifo import compute_fifo_profit, compute_expenses, compute_delivery_profits
from storage.repository import SalesRepository

logger = logging.getLogger(__name__)


def compute_global_profit(repo: SalesRepository, year: int, month: int) -> dict[int, float]:
    global_profit = {day: 0 for day in range(1, 32)}

    for sheet in repo.get_product_sheets():
        dp = compute_fifo_profit(sheet.rows, year, month)
        for day in global_profit:
            global_profit[day] += dp[day]

    ice_rows = repo.get_ice_sale_rows(year, month)
    ice_profit = compute_expenses(ice_rows, year, month, column_name="Sells", factor=50)
    for day in global_profit:
        global_profit[day] += ice_profit[day]

    delivery_rows = repo.get_delivery_rows(year, month)
    delivery_profit = compute_delivery_profits(delivery_rows, year, month)
    for day in global_profit:
        global_profit[day] += delivery_profit[day]
        if delivery_profit[day] > 0:
            logger.info("Delivery profit day %d: %d", day, delivery_profit[day])

    return global_profit


def compute_total_expenses(repo: SalesRepository, year: int, month: int) -> dict[int, float]:
    rows = repo.get_expense_rows(year, month)
    return compute_expenses(rows, year, month, column_name=" Expenses ", factor=1)
