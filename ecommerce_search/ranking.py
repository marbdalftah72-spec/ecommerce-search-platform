import math
SORTS=("relevance","price_asc","price_desc","rating","popularity","newest","name")
def business_boost(p,config):
    return (config.rating_boost*p.rating
            + config.popularity_boost*math.log1p(p.review_count)*100
            + (config.in_stock_boost if p.in_stock else -0.5)
            + (0.1 if p.discount_percent else 0.0))
def sort_hits(hits,sort):
    if sort=="price_asc": hits.sort(key=lambda h:(h.product.effective_price_cents,-h.score))
    elif sort=="price_desc": hits.sort(key=lambda h:(-h.product.effective_price_cents,-h.score))
    elif sort=="rating": hits.sort(key=lambda h:(-h.product.rating,-h.product.review_count))
    elif sort=="popularity": hits.sort(key=lambda h:-h.product.review_count)
    elif sort=="newest": hits.sort(key=lambda h:-h.product.created_at)
    elif sort=="name": hits.sort(key=lambda h:h.product.name.lower())
    else: hits.sort(key=lambda h:(-h.score,-h.product.rating,h.product.name.lower()))
    return hits
