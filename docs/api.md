# API Reference

`EcommerceSearchAPI.handle(method, path, body=None)` returns `(status, dict)`.
The same routes are served over HTTP by `python3 -m ecommerce_search serve`
via the WSGI app in `ecommerce_search.api.make_wsgi_app`.

| Method | Route | Notes |
|---|---|---|
| GET | `/health` | status and product count |
| GET | `/search?q=&category=&brand=&min_price=&max_price=&min_rating=&in_stock=1&sort=&page=&page_size=` | ranked hits, facets, suggestions |
| GET | `/products` | full catalog |
| POST | `/products` | create (201); invalid body returns 400 |
| GET/PUT/DELETE | `/products/{id}` | fetch with `price_display`, replace, delete |
| GET | `/autocomplete?q=wire` | prefix completions |
| GET | `/suggest?q=hedphones` | spelling suggestions |
| GET | `/similar/{id}` | similar products |
| GET | `/recommendations?limit=&category=` | top rated/popular in stock |
| GET | `/facets?q=` | facet counts only |
| GET | `/analytics` | searches, CTR, zero-result rate, top queries |
| POST | `/analytics/click` | record a click `{query, product_id, position}` |
| GET | `/report` | catalog + analytics report |
| GET | `/stats` | engine/index/inventory statistics |
| GET | `/inventory/low-stock?threshold=5` | low-stock products |

Sort values: `relevance`, `price_asc`, `price_desc`, `rating`, `popularity`,
`newest`, `name`. Prices are integer cents everywhere.
