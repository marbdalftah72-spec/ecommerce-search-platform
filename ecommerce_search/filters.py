from dataclasses import dataclass, field
from .pricing import price_band
from collections import Counter

@dataclass
class SearchFilters:
    categories: list = field(default_factory=list)
    brands: list = field(default_factory=list)
    tags: list = field(default_factory=list)
    min_price_cents: int = None
    max_price_cents: int = None
    min_rating: float = None
    in_stock_only: bool = False
    currency: str = None
    attributes: dict = field(default_factory=dict)
    def matches(self,p):
        if self.categories and p.category not in self.categories: return False
        if self.brands and p.brand not in self.brands: return False
        if self.tags and not set(self.tags).issubset(set(p.tags)): return False
        price=p.effective_price_cents
        if self.min_price_cents is not None and price < self.min_price_cents: return False
        if self.max_price_cents is not None and price > self.max_price_cents: return False
        if self.min_rating is not None and p.rating < self.min_rating: return False
        if self.in_stock_only and not p.in_stock: return False
        if self.currency and p.currency != self.currency: return False
        for k,v in self.attributes.items():
            if str(p.attributes.get(k)) != str(v): return False
        return True
    def to_dict(self):
        return {k:v for k,v in self.__dict__.items() if v not in (None,[],{},False)}
    @classmethod
    def from_dict(cls,d):
        known={f for f in cls.__dataclass_fields__}
        return cls(**{k:v for k,v in (d or {}).items() if k in known})

def build_facets(products):
    return {
        "category": dict(Counter(p.category for p in products).most_common()),
        "brand": dict(Counter(p.brand for p in products).most_common()),
        "price_band": dict(Counter(price_band(p.effective_price_cents) for p in products)),
        "in_stock": {"true":sum(1 for p in products if p.in_stock),
                     "false":sum(1 for p in products if not p.in_stock)},
        "rating": {"4_plus":sum(1 for p in products if p.rating>=4),
                   "3_plus":sum(1 for p in products if p.rating>=3)},
        "tags": dict(Counter(t for p in products for t in p.tags).most_common(20)),
    }
