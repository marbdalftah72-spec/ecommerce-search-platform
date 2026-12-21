"""Ecommerce Search Platform: BM25 search, facets, autocomplete, analytics."""
from .search_engine import SearchEngine
from .models import Product, SearchResult, SearchHit
from .filters import SearchFilters
from .config import SearchConfig
from .api import EcommerceSearchAPI, make_wsgi_app
from .demo_data import demo_products
__version__="1.0.0"
__all__=["SearchEngine","Product","SearchResult","SearchHit","SearchFilters",
         "SearchConfig","EcommerceSearchAPI","make_wsgi_app","demo_products","__version__"]
