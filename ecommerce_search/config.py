from dataclasses import dataclass, field

@dataclass
class SearchConfig:
    bm25_k1: float = 1.5
    bm25_b: float = 0.75
    title_boost: float = 3.0
    brand_boost: float = 2.0
    tag_boost: float = 2.0
    category_boost: float = 1.5
    description_boost: float = 1.0
    rating_boost: float = 0.15
    popularity_boost: float = 0.001
    in_stock_boost: float = 0.25
    default_page_size: int = 20
    max_page_size: int = 100
    max_query_terms: int = 12
    stopwords: frozenset = field(default_factory=lambda: frozenset(
        "a an the and or of for with in on to by at from is are".split()))
    def validate(self):
        if self.bm25_k1 <= 0: raise ValueError("bm25_k1 must be positive")
        if not 0 <= self.bm25_b <= 1: raise ValueError("bm25_b in [0,1]")
        if self.default_page_size < 1: raise ValueError("page size")
        if self.max_page_size < self.default_page_size: raise ValueError("max page size")
        return True
