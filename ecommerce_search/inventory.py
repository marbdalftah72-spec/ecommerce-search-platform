from .errors import InventoryError
class Inventory:
    def __init__(self,catalog): self.catalog=catalog; self.reservations={}
    def reserve(self,pid,qty,reservation_id):
        if qty<1: raise InventoryError("qty >= 1")
        if reservation_id in self.reservations: raise InventoryError("duplicate reservation")
        p=self.catalog.get(pid)
        if p.stock<qty: raise InventoryError("insufficient stock")
        p.stock-=qty; self.reservations[reservation_id]=(pid,qty); return True
    def release(self,reservation_id):
        if reservation_id not in self.reservations: raise InventoryError("unknown reservation")
        pid,qty=self.reservations.pop(reservation_id)
        self.catalog.get(pid).stock+=qty; return True
    def restock(self,pid,qty):
        if qty<1: raise InventoryError("qty >= 1")
        p=self.catalog.get(pid); p.stock+=qty; return p.stock
    def low_stock(self,threshold=5):
        return sorted([p for p in self.catalog.all() if p.stock<=threshold],key=lambda p:p.stock)
    def out_of_stock(self): return [p for p in self.catalog.all() if p.stock==0]
    def total_units(self): return sum(p.stock for p in self.catalog.all())
    def inventory_value_cents(self): return sum(p.stock*p.effective_price_cents for p in self.catalog.all())
