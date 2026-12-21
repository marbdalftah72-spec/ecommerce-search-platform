"""Run: python3 examples/demo.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ecommerce_search import SearchEngine, SearchFilters, demo_products, EcommerceSearchAPI

engine = SearchEngine()
engine.add_products(demo_products())
result = engine.search("wireless", filters=SearchFilters(min_rating=4.5))
print(f"{result.total} hits; facets: {result.facets['category']}")
for hit in result.hits:
    print(f"  {hit.product.name}  score={hit.score:.2f}")
print("autocomplete 'wire':", engine.autocomplete("wire"))
api = EcommerceSearchAPI(engine)
print(api.handle("GET", "/health"))
