import os
import logging

import gspread
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials

from storage.repository import SalesRepository, ProductSheet

load_dotenv()

logger = logging.getLogger(__name__)

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


class GoogleSheetsRepository(SalesRepository):

    def __init__(self):
        creds_file = os.getenv("CREDENTIALS_FILE")
        sheet_id = os.getenv("SHEET_ID")

        if not creds_file or not sheet_id:
            raise RuntimeError(
                "Missing CREDENTIALS_FILE or SHEET_ID in environment variables"
            )

        creds = Credentials.from_service_account_file(creds_file, scopes=SCOPES)
        client = gspread.authorize(creds)
        self._ss = client.open_by_key(sheet_id)
        self._worksheets = {ws.title: ws for ws in self._ss.worksheets()}
        logger.info("Connected to Google Sheets: %s", sheet_id)

    def _get_rows(self, sheet_name: str) -> list[dict]:
        ws = self._worksheets.get(sheet_name)
        if ws is None:
            logger.warning("Sheet '%s' not found", sheet_name)
            return []
        return ws.get_all_records()

    def get_product_sheets(self) -> list[ProductSheet]:
        results = []
        for name, ws in self._worksheets.items():
            if name.endswith("P"):
                results.append(ProductSheet(name=name, rows=ws.get_all_records()))
        return results

    def get_expense_rows(self, year: int, month: int) -> list[dict]:
        return self._get_rows("Expenses")

    def get_ice_sale_rows(self, year: int, month: int) -> list[dict]:
        return self._get_rows("Hielos")

    def get_delivery_rows(self, year: int, month: int) -> list[dict]:
        return self._get_rows("Bycicle account")
