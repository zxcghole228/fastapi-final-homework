import pytest
from fastapi import status
from sqlalchemy import select

from src.models.books import Book
from src.models.users import Seller

API_V1_URL_PREFIX = "/api/v1/seller"


@pytest.mark.asyncio()
async def test_create_seller(async_client):
    data = {
        "first_name": "Ivan",
        "last_name": "Ivanov",
        "e_mail": "ivan@example.com",
        "password": "supersecretpassword"
    }
    response = await async_client.post(f"{API_V1_URL_PREFIX}/", json=data)

    assert response.status_code == status.HTTP_201_CREATED
    result_data = response.json()
    assert "id" in result_data
    assert "password" not in result_data
    assert result_data["first_name"] == "Ivan"


@pytest.mark.asyncio()
async def test_get_all_sellers(db_session, async_client):
    seller1 = Seller(first_name="Ivan", last_name="Ivanov", e_mail="ivan@test.com", password="pass")
    seller2 = Seller(first_name="Petr", last_name="Petrov", e_mail="petr@test.com", password="pass")
    db_session.add_all([seller1, seller2])
    await db_session.flush()

    response = await async_client.get(f"{API_V1_URL_PREFIX}/")

    assert response.status_code == status.HTTP_200_OK
    result_data = response.json()
    assert len(result_data) == 2
    assert "password" not in result_data[0]


@pytest.mark.asyncio()
async def test_get_single_seller_with_books(db_session, async_client):
    seller = Seller(first_name="Ivan", last_name="Ivanov", e_mail="ivan@test.com", password="pass")
    db_session.add(seller)
    await db_session.flush()

    book1 = Book(title="Book 1", author="Author", year=2021, pages=100, seller_id=seller.id)
    book2 = Book(title="Book 2", author="Author", year=2022, pages=200, seller_id=seller.id)
    db_session.add_all([book1, book2])
    await db_session.flush()

    response = await async_client.get(f"{API_V1_URL_PREFIX}/{seller.id}")

    assert response.status_code == status.HTTP_200_OK
    result_data = response.json()

    assert result_data["id"] == seller.id
    assert "password" not in result_data
    assert len(result_data["books"]) == 2
    assert result_data["books"][0]["title"] == "Book 1"


@pytest.mark.asyncio()
async def test_update_seller(db_session, async_client):
    seller = Seller(first_name="Ivan", last_name="Ivanov", e_mail="ivan@test.com", password="pass")
    db_session.add(seller)
    await db_session.flush()

    data = {
        "first_name": "John",
        "last_name": "Doe",
        "e_mail": "john.doe@test.com"
    }

    response = await async_client.put(f"{API_V1_URL_PREFIX}/{seller.id}", json=data)

    assert response.status_code == status.HTTP_200_OK
    result_data = response.json()
    assert result_data["first_name"] == "John"

    updated_seller = await db_session.get(Seller, seller.id)
    assert updated_seller.first_name == "John"


@pytest.mark.asyncio()
async def test_delete_seller_cascades_books(db_session, async_client):
    seller = Seller(first_name="Ivan", last_name="Ivanov", e_mail="ivan@test.com", password="pass")
    db_session.add(seller)
    await db_session.flush()

    book = Book(title="Book 1", author="Author", year=2021, pages=100, seller_id=seller.id)
    db_session.add(book)
    await db_session.flush()
    book_id = book.id

    # Удаляем продавца
    response = await async_client.delete(f"{API_V1_URL_PREFIX}/{seller.id}")
    assert response.status_code == status.HTTP_204_NO_CONTENT

    await db_session.flush()

    # Проверяем, что продавец удален
    deleted_seller = await db_session.get(Seller, seller.id)
    assert deleted_seller is None

    # Проверяем, что книга тоже удалилась (каскадное удаление)
    deleted_book = await db_session.get(Book, book_id)
    assert deleted_book is None
