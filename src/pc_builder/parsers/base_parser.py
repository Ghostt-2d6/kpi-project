import asyncio
import aiohttp
from bs4 import BeautifulSoup
import re
from typing import List, AsyncGenerator, Iterator, Dict, Any

from ..utils.logger import with_logging
from ..utils.proxy import AuthProxy
from ..db.database import DatabaseManager

class BaseParser:
    def __init__(self, db_manager: DatabaseManager, proxy: AuthProxy, category_name: str, katalog_id: int, max_pages: int, attributes: List[str]):
        self.db = db_manager
        self.proxy = proxy
        self.category_name = category_name
        self.katalog_id = katalog_id
        self.max_pages = max_pages
        self.attributes = attributes
        self.base_url = "https://ek.ua/ua/ek-list.php"

    async def fetch_urls_async(self, urls: List[str]) -> List[str]:
        async with aiohttp.ClientSession(headers=self.proxy.get_headers()) as session:
            tasks = [self._fetch_single(session, url) for url in urls]
            return await asyncio.gather(*tasks)

    async def _fetch_single(self, session: aiohttp.ClientSession, url: str) -> str:
        async with session.get(url) as response:
            return await response.text()

    def html_to_items_generator(self, html: str) -> Iterator[Dict[str, Any]]:
        soup = BeautifulSoup(html, "html.parser")
        items = soup.find_all("table", class_="model-short-block")
        
        print(f"[{self.category_name}] Знайдено товарів на сторінці: {len(items)}")

        for i in items:
            name_tag = i.find("span", class_="u")
            name = name_tag.text if name_tag else None

            price_tag = i.find("div", class_="model-price-range")
            price = price_tag.text.split(".")[0] if price_tag else None

            desc_tag = i.find("div", class_="m-s-f2")
            description = desc_tag.text if desc_tag else None

            parsed_attrs = {}
            if description and self.attributes and self.attributes[0] is not None:
                for attr in self.attributes:
                    pattern = r"(" + re.escape(attr) + r")\s*[:\-]?\s*([^\n]+?)(?=\s*(?:" + "|".join(map(re.escape, self.attributes)) + r")|$)"
                    match = re.search(pattern, description)
                    parsed_attrs[attr] = match.group(2).strip() if match else 'Не вказано'

            if name:
                ext_num = abs(hash(name)) % (10**8)
                yield {
                    "name": name,
                    "price": price,
                    "external_number": ext_num,
                    "attributes": parsed_attrs
                }

    async def process_large_data_stream(self) -> AsyncGenerator[Dict[str, Any], None]:
        urls = [
            f"{self.base_url}?katalog_={self.katalog_id}&preset_mode_=0" if count == 0 
            else f"{self.base_url}?katalog_={self.katalog_id}&page_={count}&preset_mode_=0"
            for count in range(self.max_pages)
        ]

        chunk_size = 5
        for i in range(0, len(urls), chunk_size):
            chunk_urls = urls[i:i+chunk_size]
            html_pages = await self.fetch_urls_async(chunk_urls)

            for html in html_pages:
                for item in self.html_to_items_generator(html):
                    yield item
            
            await asyncio.sleep(1)

    @with_logging()
    async def run(self):
        async for item in self.process_large_data_stream():
            self.db.save_component(
                category=self.category_name,
                external_number=item["external_number"],
                name=item["name"],
                price=item["price"],
                attributes=item["attributes"]
            )