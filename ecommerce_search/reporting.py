import json
from collections import Counter
from .pricing import format_price
def catalog_report(engine):
    ps=engine.catalog.all()
    prices=[p.effective_price_cents for p in ps]
    return {"products":len(ps),"categories":dict(Counter(p.category for p in ps)),
            "brands":dict(Counter(p.brand for p in ps)),
            "in_stock":sum(1 for p in ps if p.in_stock),
            "out_of_stock":sum(1 for p in ps if not p.in_stock),
            "avg_price_cents":int(sum(prices)/len(prices)) if prices else 0,
            "min_price_cents":min(prices) if prices else 0,
            "max_price_cents":max(prices) if prices else 0,
            "avg_rating":round(sum(p.rating for p in ps)/len(ps),3) if ps else 0,
            "low_stock":[p.id for p in engine.inventory.low_stock()],
            "index":engine.index.stats(),"analytics":engine.analytics.summary()}
def report_markdown(engine):
    r=catalog_report(engine)
    lines=["# Catalog and Search Report","",
           f"- Products: {r['products']}",f"- In stock: {r['in_stock']}",
           f"- Out of stock: {r['out_of_stock']}",
           f"- Average price: {format_price(r['avg_price_cents'])}",
           f"- Average rating: {r['avg_rating']}","", "## Categories",""]
    for k,v in sorted(r["categories"].items()): lines.append(f"- {k}: {v}")
    lines += ["","## Brands",""]
    for k,v in sorted(r["brands"].items()): lines.append(f"- {k}: {v}")
    lines += ["","## Search analytics","","```json",
              json.dumps(r["analytics"],indent=2,default=str),"```",""]
    return "\n".join(lines)
def report_json(engine): return json.dumps(catalog_report(engine),indent=2,default=str)
