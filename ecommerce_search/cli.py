import argparse, json, sys
from .search_engine import SearchEngine
from .demo_data import demo_products
from .filters import SearchFilters
from .models import Product
from .storage import save_catalog, load_catalog, export_csv
from .reporting import report_markdown, report_json
from .pricing import format_price
from .api import make_wsgi_app

def build_engine(data=None,demo=True):
    engine=SearchEngine()
    if data: load_catalog(engine,data)
    elif demo: engine.add_products(demo_products())
    return engine

def main(argv=None):
    parser=argparse.ArgumentParser(prog="ecommerce-search",description="Ecommerce Search Platform CLI")
    parser.add_argument("--data",help="JSON catalog file")
    sub=parser.add_subparsers(dest="command",required=True)
    s=sub.add_parser("search"); s.add_argument("query",nargs="*",default=[])
    s.add_argument("--category"); s.add_argument("--brand"); s.add_argument("--sort",default="relevance")
    s.add_argument("--page",type=int,default=1); s.add_argument("--page-size",type=int,default=10)
    s.add_argument("--max-price",type=int); s.add_argument("--min-rating",type=float)
    s.add_argument("--in-stock",action="store_true"); s.add_argument("--json",action="store_true")
    sub.add_parser("list"); sub.add_parser("stats"); sub.add_parser("demo")
    a=sub.add_parser("autocomplete"); a.add_argument("prefix")
    r=sub.add_parser("report"); r.add_argument("--format",choices=["markdown","json"],default="markdown")
    sim=sub.add_parser("similar"); sim.add_argument("product_id")
    rec=sub.add_parser("recommend"); rec.add_argument("--limit",type=int,default=10); rec.add_argument("--category")
    exp=sub.add_parser("export"); exp.add_argument("path")
    imp=sub.add_parser("init-demo"); imp.add_argument("path")
    srv=sub.add_parser("serve"); srv.add_argument("--host",default="127.0.0.1"); srv.add_argument("--port",type=int,default=8000)
    args=parser.parse_args(argv)
    engine=build_engine(args.data)
    if args.command=="search":
        filters=SearchFilters(categories=[args.category] if args.category else [],
            brands=[args.brand] if args.brand else [],max_price_cents=args.max_price,
            min_rating=args.min_rating,in_stock_only=args.in_stock)
        result=engine.search(" ".join(args.query),filters=filters,sort=args.sort,
                             page=args.page,page_size=args.page_size)
        if args.json: print(json.dumps(result.to_dict(),indent=2))
        else:
            print(f"{result.total} result(s) for {result.query!r} in {result.took_ms:.1f} ms")
            for h in result.hits:
                p=h.product
                print(f"- [{p.id}] {p.name} ({p.brand}) {format_price(p.effective_price_cents,p.currency)} "
                      f"rating={p.rating} stock={p.stock} score={h.score:.3f}")
            if result.suggestions: print("Did you mean:",", ".join(result.suggestions))
        return 0
    if args.command in ("list","demo"):
        for p in engine.catalog.all():
            print(f"{p.id}\t{p.sku}\t{p.name}\t{p.brand}\t{p.category}\t{format_price(p.price_cents)}")
        return 0
    if args.command=="stats":
        print(json.dumps(engine.stats(),indent=2,default=str)); return 0
    if args.command=="autocomplete":
        print("\n".join(engine.autocomplete(args.prefix))); return 0
    if args.command=="report":
        print(report_json(engine) if args.format=="json" else report_markdown(engine)); return 0
    if args.command=="similar":
        for p in engine.similar(args.product_id): print(p.id,p.name)
        return 0
    if args.command=="recommend":
        for p in engine.recommend(args.limit,args.category): print(p.id,p.name,p.rating)
        return 0
    if args.command=="export":
        with open(args.path,"w",encoding="utf-8") as f: f.write(export_csv(engine.catalog.all()))
        print(f"exported {len(engine.catalog)} products to {args.path}"); return 0
    if args.command=="init-demo":
        save_catalog(engine,args.path); print(f"wrote demo catalog to {args.path}"); return 0
    if args.command=="serve":
        from wsgiref.simple_server import make_server
        print(f"Serving on http://{args.host}:{args.port} (Ctrl+C to stop)")
        make_server(args.host,args.port,make_wsgi_app(engine)).serve_forever()
        return 0
    return 1
if __name__=="__main__": sys.exit(main())
