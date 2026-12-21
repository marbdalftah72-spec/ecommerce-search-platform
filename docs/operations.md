# Operations

- **Persistence**: `init-demo catalog.json` writes the catalog; `--data`
  loads it. Saves are atomic (temp file + rename). CSV export/import covers
  the core columns for spreadsheet workflows.
- **Reindexing**: after bulk edits call `engine.rebuild_index()`; single
  add/update/remove operations maintain the index incrementally.
- **Analytics loop**: watch `zero_result_queries` — each is either a catalog
  gap or a synonym/stemming gap. `top_queries` and CTR show demand.
- **Inventory**: reservations decrement stock immediately and can be
  released; `low_stock` and `inventory_value_cents` feed reordering reports.
- **Scaling notes**: the index is in-memory and single-process by design.
  For larger catalogs, shard by category or move postings to a dedicated
  search service while keeping this API surface.
