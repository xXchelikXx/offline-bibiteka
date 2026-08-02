import argparse
import json
import os
import os.path
import time
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup
from requests.exceptions import ConnectionError, HTTPError


def download_pic(url):
    folder_name = "images"
    os.makedirs(folder_name, exist_ok=True)

    response = requests.get(url)
    response.raise_for_status()

    filename = os.path.split(url)[1]
    file_path = os.path.join(folder_name, filename)
    with open(file_path, "wb") as file:
        file.write(response.content)


def get_book_stat(site_of_book, text_url, full_book_image_url):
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

    full_book_stat = {
        "title": book_name,
        "author": book_author,
        "genre": book_genres,
        "release": book_year,
        "text_url": text_url,
        "image_url": full_book_image_url,
    }

    print(
        f"""Название: {book_name}
Автор: {book_author}
Жанр: {book_genres}
Год: {book_year}
"""
    )
    return full_book_stat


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
    books_urls = []
    full_books_stats = []

    parser = argparse.ArgumentParser()
    parser.add_argument("-sp", "--start_page", type=int, help="Начальная страница", default=1)
    parser.add_argument("-lp", "--last_page", type=int, help="Последняя страница", default=10)
    parser.add_argument(
        "-skip_imgs",
        action="store_true",
        help="Убирает скачивание обложек",
        required=False,
    )
    parser.add_argument(
        "-skip_txts",
        action="store_true",
        help="Убирает скачивание текстов",
        required=False,
    )
    args = parser.parse_args()

    skip_imgs = args.skip_imgs
    skip_txts = args.skip_txts
    for page_num in range(args.start_page, args.last_page):
        try:
            base_url = (
                f"https://knigofil.org/fighting-fantasy/page/{page_num}/"
            )
            response = requests.get(base_url)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "lxml")
            books = soup.find_all("div", class_="book-thumbnail")
            for book in books:
                url_book = book.find("a")["href"]
                books_urls.append(url_book)
        except HTTPError as http_err:
            print(f"Произошла ошибка! {http_err}")
        except ConnectionError as conn_err:
            print(f"Произошла ошибка соединения! {conn_err}")
            time.sleep(20)

    for site_of_book in books_urls:
        response = requests.get(site_of_book)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "lxml")
        book_image_url = soup.find("div", class_="big-book-left-block").find(
            "img"
        )["src"]
        full_book_image_url = urljoin(base_url, book_image_url)

        all_download_urls = soup.find_all("div", class_="download-link")
        text_url = None
        for url in all_download_urls:
            download_url = url.find("a")["href"]
            extention = Path(download_url).suffix
            if extention == ".txt":
                text_url = urljoin(base_url, download_url)
                break
        if text_url is None or full_book_image_url is None:
            print(
                "Ссылка на текстовый файл или обложку для книги не найдена.\n"
            )
            continue
        else:
            print(
                f"""Ссылка на текстовый файл: {text_url}
Ссылка на обложку: {full_book_image_url}"""
            )

        full_books_stats.append(
            get_book_stat(site_of_book, text_url, full_book_image_url)
        )
        if skip_imgs == False:
            download_pic(full_book_image_url)
        if skip_txts == False:
            download_text(text_url)

    with open("full_books_stats.json", "w", encoding="UTF-8") as file:
        json.dump(full_books_stats, file, ensure_ascii=False)


if __name__ == "__main__":
    main()
