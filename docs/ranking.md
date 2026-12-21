# Ranking Guide

Scoring combines text relevance with business signals:

1. **BM25** per query term over a field-weighted index. Default boosts:
   name 3.0, brand 2.0, tags 2.0, category 1.5, description 1.0.
   `k1=1.5`, `b=0.75` (tune in `SearchConfig`).
2. **Phrase bonus** (+2.0) when the full query phrase appears in the name.
3. **Business boost**: rating, log popularity, in-stock bonus (out-of-stock
   penalty), and a small discount bonus.

Tokenization lowercases, strips accents, removes stopwords, and applies a
light stemmer so `headphones` and `headphone` meet. Zero-result queries get
edit-distance spelling suggestions from the index vocabulary. Autocomplete is
prefix matching over names, brands, categories, and tags, weighted by
frequency. Similar products use Jaccard similarity over name/tag/category
tokens plus same-category and same-brand bonuses.
