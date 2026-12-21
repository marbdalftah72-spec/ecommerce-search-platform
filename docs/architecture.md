# Architecture

Data flows in one direction: products enter through `Catalog` (validation and
SKU uniqueness), are tokenized per field with boosts, and land in the
`InvertedIndex`. A query is tokenized the same way, candidate documents come
from posting lists, structured `SearchFilters` narrow the pool, BM25 plus
business boosts (rating, popularity, stock, discount) produce scores, and
`ranking.sort_hits` orders them. Facets are computed over the full matched
pool before pagination, so counts describe the whole result set.

Subsystems are deliberately decoupled: `inventory` mutates stock through the
catalog, `analytics` only observes searches and clicks, `reporting` reads,
`storage` serializes, and `api`/`cli` are thin adapters over `SearchEngine`.
Swapping the in-memory catalog for a database means replacing `Catalog` and
rebuilding the index on startup (`rebuild_index`).
