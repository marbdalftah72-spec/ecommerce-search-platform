from collections import Counter, defaultdict
import math
from .tokenizer import tokenize

class InvertedIndex:
    """Field-weighted inverted index with BM25 statistics."""
    def __init__(self, config):
        self.config=config
        self.postings=defaultdict(dict)   # term -> {doc_id: weighted_tf}
        self.doc_lengths={}
        self.doc_terms={}
        self.total_length=0.0
    @property
    def doc_count(self): return len(self.doc_lengths)
    @property
    def avg_doc_length(self):
        return self.total_length/self.doc_count if self.doc_count else 0.0
    @property
    def vocabulary(self): return set(self.postings)
    def _field_tokens(self,p):
        c=self.config
        return [(p.name,c.title_boost),(p.brand,c.brand_boost),
                (" ".join(p.tags),c.tag_boost),(p.category,c.category_boost),
                (p.description,c.description_boost),
                (" ".join(f"{k} {v}" for k,v in p.attributes.items()),1.0)]
    def add(self,p):
        if p.id in self.doc_lengths: self.remove(p.id)
        weighted=Counter(); length=0.0
        for text,boost in self._field_tokens(p):
            toks=tokenize(text,self.config.stopwords)
            length+=len(toks)*boost
            for t in toks: weighted[t]+=boost
        self.doc_terms[p.id]=dict(weighted)
        self.doc_lengths[p.id]=length; self.total_length+=length
        for term,tf in weighted.items(): self.postings[term][p.id]=tf
    def remove(self,doc_id):
        if doc_id not in self.doc_lengths: return False
        for term in self.doc_terms.pop(doc_id,{}):
            self.postings[term].pop(doc_id,None)
            if not self.postings[term]: del self.postings[term]
        self.total_length-=self.doc_lengths.pop(doc_id)
        return True
    def clear(self):
        self.postings.clear(); self.doc_lengths.clear(); self.doc_terms.clear(); self.total_length=0.0
    def idf(self,term):
        df=len(self.postings.get(term,{})); n=self.doc_count
        return math.log(1+(n-df+0.5)/(df+0.5)) if n else 0.0
    def bm25(self,term,doc_id):
        tf=self.postings.get(term,{}).get(doc_id,0.0)
        if not tf: return 0.0
        k1,b=self.config.bm25_k1,self.config.bm25_b
        dl=self.doc_lengths.get(doc_id,0.0); avg=self.avg_doc_length or 1.0
        return self.idf(term)*tf*(k1+1)/(tf+k1*(1-b+b*dl/avg))
    def candidates(self,terms):
        out=set()
        for t in terms: out.update(self.postings.get(t,{}))
        return out
    def stats(self):
        return {"documents":self.doc_count,"terms":len(self.postings),
                "avg_doc_length":round(self.avg_doc_length,3),
                "postings":sum(len(v) for v in self.postings.values())}
