import json
from urllib.parse import urlparse, parse_qs
from .models import Product
from .filters import SearchFilters
from .errors import NotFoundError, ValidationError, DuplicateError, QueryError
from .reporting import catalog_report
from .pricing import format_price

class EcommerceSearchAPI:
    """Framework-free API-like interface: handle(method, path, body) -> (status, dict)."""
    def __init__(self,engine): self.engine=engine
    def handle(self,method,path,body=None,query=None):
        parsed=urlparse(path); route=parsed.path.rstrip("/") or "/"
        params={k:v[0] for k,v in parse_qs(parsed.query).items()}
        if query: params.update(query)
        body=body or {}
        try:
            return self._dispatch(method.upper(),route,params,body)
        except NotFoundError as e: return 404,{"error":str(e)}
        except (ValidationError,DuplicateError,QueryError,ValueError,KeyError,TypeError) as e:
            return 400,{"error":str(e)}
    def _dispatch(self,method,route,params,body):
        e=self.engine
        if route in ("/","/health") and method=="GET":
            return 200,{"status":"ok","service":"ecommerce-search-platform","products":len(e.catalog)}
        if route=="/search" and method=="GET":
            filters=SearchFilters(
                categories=[params["category"]] if params.get("category") else [],
                brands=[params["brand"]] if params.get("brand") else [],
                min_price_cents=int(params["min_price"]) if params.get("min_price") else None,
                max_price_cents=int(params["max_price"]) if params.get("max_price") else None,
                min_rating=float(params["min_rating"]) if params.get("min_rating") else None,
                in_stock_only=params.get("in_stock") in ("1","true","True"))
            result=e.search(params.get("q",""),filters=filters,sort=params.get("sort","relevance"),
                            page=int(params.get("page",1)),page_size=int(params.get("page_size",20)))
            return 200,result.to_dict()
        if route=="/products" and method=="GET":
            ps=e.catalog.all()
            return 200,{"total":len(ps),"products":[p.to_dict() for p in ps]}
        if route=="/products" and method=="POST":
            p=Product.from_dict(body); e.add_product(p)
            return 201,p.to_dict()
        if route.startswith("/products/"):
            pid=route.split("/")[2]
            if method=="GET":
                p=e.catalog.get(pid); d=p.to_dict(); d["price_display"]=format_price(p.effective_price_cents,p.currency)
                return 200,d
            if method=="DELETE": e.remove_product(pid); return 200,{"deleted":pid}
            if method=="PUT":
                body=dict(body); body["id"]=pid; p=Product.from_dict(body); e.update_product(p)
                return 200,p.to_dict()
        if route=="/autocomplete" and method=="GET":
            return 200,{"suggestions":e.autocomplete(params.get("q",""),int(params.get("limit",10)))}
        if route=="/suggest" and method=="GET":
            return 200,{"suggestions":e.suggest(params.get("q",""))}
        if route.startswith("/similar/") and method=="GET":
            return 200,{"products":[p.to_dict() for p in e.similar(route.split("/")[2])]}
        if route=="/recommendations" and method=="GET":
            return 200,{"products":[p.to_dict() for p in e.recommend(int(params.get("limit",10)),params.get("category"))]}
        if route=="/facets" and method=="GET":
            return 200,e.search(params.get("q",""),record=False).facets
        if route=="/analytics" and method=="GET": return 200,e.analytics.summary()
        if route=="/analytics/click" and method=="POST":
            e.analytics.record_click(body.get("query",""),body["product_id"],int(body.get("position",0)))
            return 201,{"recorded":True}
        if route=="/report" and method=="GET": return 200,catalog_report(e)
        if route=="/stats" and method=="GET": return 200,e.stats()
        if route=="/inventory/low-stock" and method=="GET":
            return 200,{"products":[p.to_dict() for p in e.inventory.low_stock(int(params.get("threshold",5)))]}
        return 404,{"error":f"no route {method} {route}"}

def make_wsgi_app(engine):
    api=EcommerceSearchAPI(engine)
    def app(environ,start_response):
        length=int(environ.get("CONTENT_LENGTH") or 0)
        raw=environ["wsgi.input"].read(length) if length else b""
        body=json.loads(raw) if raw else {}
        path=environ.get("PATH_INFO","/")
        if environ.get("QUERY_STRING"): path+="?"+environ["QUERY_STRING"]
        status,payload=api.handle(environ.get("REQUEST_METHOD","GET"),path,body)
        data=json.dumps(payload).encode()
        start_response(f"{status} OK",[("Content-Type","application/json"),
                                        ("Content-Length",str(len(data)))])
        return [data]
    return app
