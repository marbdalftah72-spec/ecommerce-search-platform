from .errors import NotFoundError, DuplicateError
from .validation import validate_product
class Catalog:
    def __init__(self):
        self._by_id={}; self._sku_to_id={}
    def __len__(self): return len(self._by_id)
    def __contains__(self,pid): return pid in self._by_id
    def add(self,p,replace=False):
        validate_product(p)
        if p.id in self._by_id and not replace: raise DuplicateError(f"duplicate id {p.id}")
        owner=self._sku_to_id.get(p.sku)
        if owner and owner!=p.id: raise DuplicateError(f"duplicate sku {p.sku}")
        old=self._by_id.get(p.id)
        if old: self._sku_to_id.pop(old.sku,None)
        self._by_id[p.id]=p; self._sku_to_id[p.sku]=p.id; return p
    def get(self,pid):
        if pid not in self._by_id: raise NotFoundError(f"product {pid}")
        return self._by_id[pid]
    def find_by_sku(self,sku):
        pid=self._sku_to_id.get(sku)
        return self._by_id.get(pid) if pid else None
    def remove(self,pid):
        p=self.get(pid); del self._by_id[pid]; self._sku_to_id.pop(p.sku,None); return p
    def all(self): return list(self._by_id.values())
    def clear(self): self._by_id.clear(); self._sku_to_id.clear()
    def categories(self): return sorted({p.category for p in self.all()})
    def brands(self): return sorted({p.brand for p in self.all()})
