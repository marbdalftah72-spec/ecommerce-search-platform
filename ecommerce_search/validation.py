import re
from .errors import ValidationError
SKU_RE = re.compile(r"^[A-Z0-9][A-Z0-9\-_]{2,31}$")
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9\-_]{0,63}$")

def validate_product(p):
    errs = []
    if not ID_RE.match(p.id or ""): errs.append("invalid id")
    if not SKU_RE.match(p.sku or ""): errs.append("invalid sku")
    if not (p.name or "").strip(): errs.append("name required")
    if len(p.name or "") > 300: errs.append("name too long")
    if not (p.brand or "").strip(): errs.append("brand required")
    if not (p.category or "").strip(): errs.append("category required")
    if p.price_cents < 0: errs.append("price_cents negative")
    if p.stock < 0: errs.append("stock negative")
    if not 0 <= p.rating <= 5: errs.append("rating in [0,5]")
    if p.review_count < 0: errs.append("review_count negative")
    if not 0 <= p.discount_percent <= 90: errs.append("discount in [0,90]")
    if len(p.currency or "") != 3 or not p.currency.isalpha(): errs.append("currency 3 letters")
    if not isinstance(p.tags, list): errs.append("tags must be list")
    if errs: raise ValidationError("; ".join(errs))
    return True

def validate_query(q, max_terms=12):
    if q is None: raise ValidationError("query required")
    if len(q) > 500: raise ValidationError("query too long")
    if len(q.split()) > max_terms: raise ValidationError("too many terms")
    return True

def validate_pagination(page, page_size, max_page_size=100):
    if page < 1: raise ValidationError("page >= 1")
    if page_size < 1 or page_size > max_page_size: raise ValidationError("page_size out of range")
    return True

def sanitize_text(s):
    return re.sub(r"\s+", " ", (s or "").strip())
