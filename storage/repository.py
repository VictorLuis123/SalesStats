from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class ProductSheet:
    name: str
    rows: list[dict]


class SalesRepository(ABC):

    @abstractmethod
    def get_product_sheets(self) -> list[ProductSheet]:
        ...

    @abstractmethod
    def get_expense_rows(self, year: int, month: int) -> list[dict]:
        ...

    @abstractmethod
    def get_ice_sale_rows(self, year: int, month: int) -> list[dict]:
        ...

    @abstractmethod
    def get_delivery_rows(self, year: int, month: int) -> list[dict]:
        ...
