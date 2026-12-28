from html import escape
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


def parsing_beautifulsoup(url):
    """
    뷰티풀 수프로 파싱하는 함수
    :param url: paring할 URL. 여기선 YES24 Link
    :return: BeautifulSoup soup Object
    """

    data = requests.get(url, timeout=15)
    data.raise_for_status()

    html = data.text
    soup = BeautifulSoup(html, 'html.parser')
    return soup


def extract_book_data(soup):
    """
    BeautifulSoup Object에서 book data를 추출하는 함수
    :param soup: BeautifulSoup soup Object
    :return: contents(str)
    """

    upload_contents = ''
    new_books = soup.select(".goodsTxtInfo")
    url_prefix = "https://www.yes24.com"

    for new_book in new_books:
        links = new_book.select("a")
        prices = new_book.select(".priceB")
        if len(links) < 2 or not prices:
            continue
        url_suffix = links[1].attrs.get("href")
        if not url_suffix:
            continue
        try:
            url = urljoin(url_prefix, url_suffix)
            parsed = urlparse(url)
            valid = parsed.scheme in ("http", "https") and parsed.hostname in ("www.yes24.com", "yes24.com")
        except ValueError:
            continue
        if not valid:
            continue

        book_name = escape(links[0].text)
        price = escape(prices[0].text)
        content = f'<a href="{escape(url, quote=True)}">{book_name}</a>, {price}<br/>\n'
        upload_contents += content

    return upload_contents
