import asyncio
import itertools

import msgspec
from wreq import Client, Emulation


class PriceMin(msgspec.Struct):
    amount: str


class Prices(msgspec.Struct):
    price_min: PriceMin | None = None


class Product(msgspec.Struct):
    full_name: str
    description_list: list[str]
    prices: Prices | None = None


class Page(msgspec.Struct):
    current: int
    last: int


class Root(msgspec.Struct):
    total: int
    page: Page
    products: list[Product]


URL = "https://catalog.onliner.by/sdapi/catalog.api/search/dram"
HEADERS = {
    "accept": "application/json, text/plain, */*",
    "accept-language": "ru-RU,ru;q=0.9",
    "referer": "https://onliner.by",
    "x-onliner-client": "type=web; version=1.0.0; application=catalog",
}
WORKERS = 5

decoder = msgspec.json.Decoder(Root)

async def fetch_page(client: Client, page: int) -> Root:
    query = [
        ("group", "0"),
        ("group_limit", "0"),
        ("limit", "30"),
        ("dramkit[0]", "ddr5dimm"),
        ("dramkit[operation]", "union"),
        ("page", str(page)),
    ]
    async with client.get(URL, query=query, headers=HEADERS) as resp:
        resp.raise_for_status()
        return decoder.decode(await resp.bytes())


def extract_priced(items: list[Product]) -> tuple[list[Product], bool]:
    valid: list[Product] = []
    for p in items:
        if not p.prices or not p.prices.price_min:
            return valid, True
        valid.append(p)
    return valid, False


async def worker(
    client: Client,
    pages: itertools.count,
    last_page: int,
    stop_event: asyncio.Event,
    results: dict[int, list[Product]],
) -> None:
    while not stop_event.is_set():
        page = next(pages)
        print(page)
        if page > last_page:
            break

        root = await fetch_page(client, page)
        if not root.products:
            stop_event.set()
            break

        valid, hit_unpriced = extract_priced(root.products)
        results[page] = valid

        if hit_unpriced:
            stop_event.set()
            break


async def main() -> list[Product]:
    results: dict[int, list[Product]] = {}
    stop_event = asyncio.Event()

    async with Client(emulation=Emulation.Chrome145, cookie_store=True) as client:
        first = await fetch_page(client, 1)
        print(f"Всего найдено товаров: {first.total}")

        valid, hit_unpriced = extract_priced(first.products)
        results[1] = valid

        if not hit_unpriced and first.page.last > 1:
            pages = itertools.count(2)
            async with asyncio.TaskGroup() as tg:
                for _ in range(min(WORKERS, first.page.last - 1)):
                    tg.create_task(
                        worker(client, pages, first.page.last, stop_event, results)
                    )

    return [p for page in sorted(results) for p in results[page]]


def price_per_gb(p: Product) -> float:
    return float(p.prices.price_min.amount) / int(p.description_list[0].split()[0])


if __name__ == "__main__":
    products = asyncio.run(main())
    print(f"Количество просканированных: {len(products)}")
    for item in sorted(products, key=price_per_gb)[:5]:
        print(f"{item.full_name}: {price_per_gb(item):.2f} BYN/ГБ")
