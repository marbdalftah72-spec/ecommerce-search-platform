import time
from collections import Counter
from .config import SearchConfig
from .catalog import Catalog
from .index import InvertedIndex
from .filters import SearchFilters, build_facets
from .models import SearchHit, SearchResult
from .ranking import business_boost, sort_hits, SORTS
from .tokenizer import tokenize, levenshtein
from .validation import validate_query, validate_pagination
from .errors import QueryError
from .analytics import Analytics
from .inventory import Inventory

class SearchEngine:
    def __init__(self, config=None):
        self.config=config or SearchConfig(); self.config.validate()
        self.catalog=Catalog(); self.index=InvertedIndex(self.config)
        self.analytics=Analytics(); self.inventory=Inventory(self.catalog)
    def add_product(self,p,replace=False):
        self.catalog.add(p,replace=replace); self.index.add(p); return p
    def add_products(self,products):
        for p in products: self.add_product(p)
        return len(products)
    def remove_product(self,pid):
        p=self.catalog.remove(pid); self.index.remove(pid); return p
    def update_product(self,p):
        return self.add_product(p,replace=True)
    def rebuild_index(self):
        self.index.clear()
        for p in self.catalog.all(): self.index.add(p)
        return self.index.stats()
    def search(self,query="",filters=None,sort="relevance",page=1,page_size=None,record=True):
        start=time.perf_counter()
        page_size=page_size or self.config.default_page_size
        validate_query(query or "",self.config.max_query_terms)
        validate_pagination(page,page_size,self.config.max_page_size)
        if sort not in SORTS: raise QueryError(f"unknown sort {sort}")
        filters=filters or SearchFilters()
        terms=tokenize(query or "",self.config.stopwords)
        if terms:
            candidate_ids=self.index.candidates(terms)
            pool=[self.catalog.get(i) for i in candidate_ids if i in self.catalog]
        else:
            pool=self.catalog.all()
        matched=[p for p in pool if filters.matches(p)]
        facets=build_facets(matched)
        hits=[]
        for p in matched:
            score=0.0; matched_terms=[]
            for t in terms:
                s=self.index.bm25(t,p.id)
                if s: matched_terms.append(t)
                score+=s
            if terms and not matched_terms: continue
            # phrase bonus
            if len(terms)>1 and " ".join(terms) in " ".join(tokenize(p.name,self.config.stopwords)):
                score+=2.0
            score+=business_boost(p,self.config) if terms else business_boost(p,self.config)
            hits.append(SearchHit(p,score,matched_terms))
        sort_hits(hits,sort)
        total=len(hits)
        lo=(page-1)*page_size; page_hits=hits[lo:lo+page_size]
        suggestions=self.suggest(query) if total==0 and query else []
        result=SearchResult(query or "",total,page,page_size,page_hits,facets,
                            (time.perf_counter()-start)*1000,suggestions)
        if record: self.analytics.record_search(query or "",total,filters.to_dict())
        return result
    def autocomplete(self,prefix,limit=10):
        prefix=(prefix or "").strip().lower()
        if not prefix: return []
        counts=Counter()
        for p in self.catalog.all():
            for text in (p.name,p.brand,p.category," ".join(p.tags)):
                for tok in tokenize(text,frozenset(),do_stem=False):
                    if tok.startswith(prefix): counts[tok]+=1
            if p.name.lower().startswith(prefix): counts[p.name]+=2
        return [t for t,_ in counts.most_common(limit)]
    def suggest(self,query,limit=5):
        terms=tokenize(query or "",self.config.stopwords,do_stem=False)
        vocab=self.index.vocabulary; out=[]
        for term in terms:
            if term in vocab: continue
            close=sorted(((levenshtein(term,v),v) for v in vocab if abs(len(v)-len(term))<=2))
            for dist,v in close[:limit]:
                if dist<=2 and v not in out: out.append(v)
        return out[:limit]
    def similar(self,pid,limit=5):
        base=self.catalog.get(pid)
        terms=set(tokenize(base.name+" "+" ".join(base.tags)+" "+base.category,self.config.stopwords))
        scored=[]
        for p in self.catalog.all():
            if p.id==pid: continue
            other=set(tokenize(p.name+" "+" ".join(p.tags)+" "+p.category,self.config.stopwords))
            sim=len(terms&other)/len(terms|other) if terms|other else 0
            if p.category==base.category: sim+=0.2
            if p.brand==base.brand: sim+=0.1
            scored.append((sim,p))
        scored.sort(key=lambda x:-x[0])
        return [p for s,p in scored[:limit] if s>0]
    def recommend(self,limit=10,category=None):
        pool=[p for p in self.catalog.all() if p.in_stock and (not category or p.category==category)]
        pool.sort(key=lambda p:-(p.rating*100+p.review_count))
        return pool[:limit]
    def stats(self):
        products=self.catalog.all()
        return {"products":len(products),"categories":len(self.catalog.categories()),
                "brands":len(self.catalog.brands()),
                "in_stock":sum(1 for p in products if p.in_stock),
                "index":self.index.stats(),
                "inventory_units":self.inventory.total_units(),
                "inventory_value_cents":self.inventory.inventory_value_cents(),
                "analytics":self.analytics.summary()}
