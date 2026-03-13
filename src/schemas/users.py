from pydantic import BaseModel

from .books import ReturnedBook

__all__ = [
    "BaseSeller",
    "IncomingSeller",
    "ReturnedSeller",
    "ReturnedSellerWithBooks",
]


# схема для описания продавца
class BaseSeller(BaseModel):
    first_name: str
    last_name: str
    e_mail: str


# схема для регистрации
class IncomingSeller(BaseSeller):
    password: str


# схема для ответов
class ReturnedSeller(BaseSeller):
    id: int


# Схема для предоставления инфы о продавце и списка его книг
class ReturnedSellerWithBooks(ReturnedSeller):
    books: list[ReturnedBook]
