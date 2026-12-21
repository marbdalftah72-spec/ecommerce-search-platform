# Ecommerce Search Platform

A runnable product search platform in pure Python (standard library only):
field-weighted BM25 ranking over an inverted index, faceted filtering, autocomplete,
spelling suggestions, similar-product and recommendation engines, inventory
reservations, search analytics, reporting, JSON/CSV persistence, a CLI, and a
framework-free API (plus a WSGI app you can serve with the built-in server).

## Quick start

```bash
python3 -m ecommerce_search search wireless headphones
python3 -m ecommerce_search search --category Audio --max-price 10000 --sort price_asc
python3 -m ecommerce_search autocomplete wire
python3 -m ecommerce_search stats
python3 -m ecommerce_search report
python3 -m ecommerce_search recommend --limit 5
python3 -m ecommerce_search similar p001
python3 -m ecommerce_search init-demo catalog.json
python3 -m ecommerce_search --data catalog.json search keyboard
python3 -m ecommerce_search serve --port 8000   # then GET /search?q=wireless
```

## Library use

```python
from ecommerce_search import SearchEngine, SearchFilters, demo_products

engine = SearchEngine()
engine.add_products(demo_products())
result = engine.search("wireless headphones",
                       filters=SearchFilters(in_stock_only=True, min_rating=4.5),
                       sort="relevance", page=1, page_size=10)
for hit in result.hits:
    print(hit.product.name, hit.score)
print(result.facets)
print(engine.autocomplete("wire"))
print(engine.similar("p001"))
```

## API-like interface

```python
from ecommerce_search import EcommerceSearchAPI
api = EcommerceSearchAPI(engine)
status, payload = api.handle("GET", "/search?q=wireless&category=Audio")
status, payload = api.handle("POST", "/products", {...})
```

Routes: `GET /health`, `GET /search`, `GET|POST /products`,
`GET|PUT|DELETE /products/{id}`, `GET /autocomplete`, `GET /suggest`,
`GET /similar/{id}`, `GET /recommendations`, `GET /facets`,
`GET /analytics`, `POST /analytics/click`, `GET /report`, `GET /stats`,
`GET /inventory/low-stock`.

## Architecture

| Module | Responsibility |
|---|---|
| `models` | Product, SearchHit, SearchResult, events |
| `config` | BM25 parameters and field boosts |
| `tokenizer` | Normalization, stemming, edit distance |
| `index` | Field-weighted inverted index, BM25 scoring |
| `catalog` | Product store with SKU uniqueness |
| `search_engine` | Query execution, facets, autocomplete, similar, recommend |
| `filters` | Structured filters and facet building |
| `ranking` | Business boosts and sort orders |
| `inventory` | Reservations, restock, low-stock |
| `analytics` | Query/click tracking, zero-result and CTR metrics |
| `pricing` | Formatting, discounts, tax, price bands |
| `validation` | Product/query/pagination validation |
| `storage` | JSON persistence, CSV import/export |
| `reporting` | Catalog/search reports (Markdown, JSON) |
| `demo_data` | 30-product demo catalog |
| `api` | Route dispatcher + WSGI app |
| `cli` | Command-line interface |
| `errors` | Typed exceptions |

See `docs/` for the architecture, API reference, ranking guide, and operations notes.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Author

Ammar, AI Engineer.

## License

MIT — see `LICENSE`.


---

## 🖼️ Project Snapshot

![Ecommerce Search cover](https://capsule-render.vercel.app/api?type=waving&color=0:ff9966,100:ff5e62&height=160&section=header&text=Ecommerce%20Search&fontSize=38&fontColor=ffffff&animation=fadeIn)

![Ecommerce Search repository card](https://github-readme-stats.vercel.app/api/pin/?username=marbdalftah72-spec&repo=ecommerce-search-platform&theme=tokyonight&hide_border=true)

[🌐 Portfolio](https://marbdalftah72-spec.github.io/portfolio/) · [🐙 GitHub Profile](https://github.com/marbdalftah72-spec)
