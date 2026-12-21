import json, os, csv, io
from .models import Product
def save_catalog(engine,path):
    data={"version":1,"products":[p.to_dict() for p in engine.catalog.all()]}
    tmp=str(path)+".tmp"
    with open(tmp,"w",encoding="utf-8") as f: json.dump(data,f,indent=2,ensure_ascii=False)
    os.replace(tmp,path); return path
def load_catalog(engine,path):
    with open(path,encoding="utf-8") as f: data=json.load(f)
    count=0
    for d in data.get("products",[]):
        engine.add_product(Product.from_dict(d),replace=True); count+=1
    return count
def export_csv(products):
    out=io.StringIO(); w=csv.writer(out)
    w.writerow(["id","sku","name","brand","category","price_cents","rating","stock"])
    for p in products: w.writerow([p.id,p.sku,p.name,p.brand,p.category,p.price_cents,p.rating,p.stock])
    return out.getvalue()
def import_csv(engine,text):
    count=0
    for row in csv.DictReader(io.StringIO(text)):
        engine.add_product(Product(id=row["id"],sku=row["sku"],name=row["name"],brand=row["brand"],
            category=row["category"],price_cents=int(row["price_cents"] or 0),
            rating=float(row["rating"] or 0),stock=int(row["stock"] or 0)),replace=True)
        count+=1
    return count
