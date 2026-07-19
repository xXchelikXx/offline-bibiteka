import os
import os.path
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup


def download_pic(url):
    folder_name = "images"
    os.makedirs(folder_name, exist_ok=True)

    response = requests.get(url)
    response.raise_for_status()

    filename = os.path.split(url)[1]
    file_path = os.path.join(folder_name, filename)
    with open(file_path, "wb") as file:
        file.write(response.content)


def get_book_stat(site_of_book):
    response = requests.get(site_of_book)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "lxml")
    book_name = soup.find("h1", class_="big-book-value").text
    book_stats = soup.find_all("div", class_="big-book-stat")
    all_info_book = []
    for stat in book_stats:
        if stat.find("a") is None:
            continue
        book_info = stat.find("a").text
        all_info_book.append(book_info)

    book_author = all_info_book[0]
    book_genres = all_info_book[1]
    book_year = all_info_book[2]

    print(
        f"""Название: {book_name}
Автор: {book_author}
Жанр: {book_genres}
Год: {book_year}
"""
    )


def download_text(text_url):
    folder_name = "books"
    os.makedirs(folder_name, exist_ok=True)

    response = requests.get(text_url)
    response.raise_for_status()

    filename = os.path.split(text_url)[1]
    file_path = os.path.join(folder_name, filename)
    with open(file_path, "wb") as file:
        file.write(response.content)


def main():
    base_url = "https://knigofil.org"
    response = requests.get(base_url)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "lxml")
    books = soup.find_all("div", class_="book-thumbnail")
    books_urls = []
    for book in books:
        url_book = book.find("a")["href"]
        books_urls.append(url_book)

    for site_of_book in books_urls:
        response = requests.get(site_of_book)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "lxml")
        book_image_url = soup.find("div", class_="big-book-left-block").find("img")["src"]
        full_book_image_url = urljoin(base_url, book_image_url)

        all_download_urls = soup.find_all("div", class_="download-link")
        text_url = None
        for url in all_download_urls:
            download_url = url.find("a")["href"]
            extention = Path(download_url).suffix
            if extention == ".txt":
                text_url = urljoin(base_url, download_url)
                break
        if text_url is None:
            print("Ссылка на текстовый файл для книги не найден.")
            continue

        get_book_stat(site_of_book)
        download_pic(full_book_image_url)
        download_text(text_url)


if __name__ == "__main__":
    main()
