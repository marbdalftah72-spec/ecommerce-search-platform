from dataclasses import dataclass, field, asdict
import time

@dataclass
class Product:
    id: str
    sku: str
    name: str
    brand: str
    category: str
    description: str = ""
    price_cents: int = 0
    currency: str = "USD"
    rating: float = 0.0
    review_count: int = 0
    stock: int = 0
    tags: list = field(default_factory=list)
    attributes: dict = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)
    discount_percent: float = 0.0
    @property
    def in_stock(self): return self.stock > 0
    @property
    def effective_price_cents(self):
        return int(round(self.price_cents * (1 - self.discount_percent/100.0)))
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d):
        known = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in d.items() if k in known})

@dataclass
class SearchHit:
    product: Product
    score: float
    matched_terms: list = field(default_factory=list)
    def to_dict(self):
        d = self.product.to_dict(); d["_score"] = round(self.score, 6)
        d["_matched_terms"] = list(self.matched_terms); return d

@dataclass
class SearchResult:
    query: str
    total: int
    page: int
    page_size: int
    hits: list = field(default_factory=list)
    facets: dict = field(default_factory=dict)
    took_ms: float = 0.0
    suggestions: list = field(default_factory=list)
    @property
    def total_pages(self):
        return (self.total + self.page_size - 1)//self.page_size if self.page_size else 0
    def to_dict(self):
        return {"query": self.query, "total": self.total, "page": self.page,
                "page_size": self.page_size, "total_pages": self.total_pages,
                "took_ms": round(self.took_ms,3), "facets": self.facets,
                "suggestions": self.suggestions,
                "hits": [h.to_dict() for h in self.hits]}

@dataclass
class SearchEvent:
    query: str
    result_count: int
    timestamp: float = field(default_factory=time.time)
    filters: dict = field(default_factory=dict)
@dataclass
class ClickEvent:
    query: str
    product_id: str
    position: int = 0
    timestamp: float = field(default_factory=time.time)
