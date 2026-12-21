import unittest, tempfile, os, json
from ecommerce_search import SearchEngine, demo_products, EcommerceSearchAPI
from ecommerce_search.storage import save_catalog, load_catalog, export_csv, import_csv
from ecommerce_search.reporting import catalog_report, report_markdown, report_json
from ecommerce_search.errors import InventoryError

class TestAPI(unittest.TestCase):
    def setUp(self):
        self.e=SearchEngine(); self.e.add_products(demo_products()); self.api=EcommerceSearchAPI(self.e)
    def test_health(self):
        s,b=self.api.handle("GET","/health"); self.assertEqual(s,200); self.assertEqual(b["status"],"ok")
    def test_search_route(self):
        s,b=self.api.handle("GET","/search?q=wireless"); self.assertEqual(s,200); self.assertGreater(b["total"],0)
    def test_search_filter_route(self):
        s,b=self.api.handle("GET","/search?category=Audio"); self.assertTrue(all(h["category"]=="Audio" for h in b["hits"]))
    def test_get_product(self):
        s,b=self.api.handle("GET","/products/p001"); self.assertEqual(s,200); self.assertIn("price_display",b)
    def test_get_missing(self):
        s,b=self.api.handle("GET","/products/nope"); self.assertEqual(s,404)
    def test_create_and_delete(self):
        body={"id":"px1","sku":"SKU-X1","name":"Test Gadget","brand":"Acme","category":"Gadgets","price_cents":999,"stock":3}
        s,b=self.api.handle("POST","/products",body); self.assertEqual(s,201)
        s,b=self.api.handle("DELETE","/products/px1"); self.assertEqual(s,200)
    def test_create_invalid(self):
        s,b=self.api.handle("POST","/products",{"id":"x"}); self.assertEqual(s,400)
    def test_autocomplete_route(self):
        s,b=self.api.handle("GET","/autocomplete?q=wire"); self.assertEqual(s,200); self.assertTrue(b["suggestions"])
    def test_recommendations_route(self):
        s,b=self.api.handle("GET","/recommendations?limit=3"); self.assertEqual(len(b["products"]),3)
    def test_unknown_route(self):
        s,b=self.api.handle("GET","/bogus"); self.assertEqual(s,404)
    def test_report_route(self):
        s,b=self.api.handle("GET","/report"); self.assertEqual(b["products"],30)
    def test_click_route(self):
        s,b=self.api.handle("POST","/analytics/click",{"query":"wireless","product_id":"p001"})
        self.assertEqual(s,201)

class TestStorageAnalyticsInventory(unittest.TestCase):
    def setUp(self):
        self.e=SearchEngine(); self.e.add_products(demo_products())
    def test_save_load_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            path=os.path.join(d,"cat.json"); save_catalog(self.e,path)
            e2=SearchEngine(); n=load_catalog(e2,path)
            self.assertEqual(n,30); self.assertEqual(e2.search("headphones").total,1)
    def test_csv_export_import(self):
        text=export_csv(self.e.catalog.all()); self.assertIn("SKU-0001",text)
        e2=SearchEngine(); self.assertEqual(import_csv(e2,text),30)
    def test_analytics_counts(self):
        self.e.search("wireless"); self.e.search("zzzzqq")
        a=self.e.analytics.summary()
        self.assertEqual(a["searches"],2); self.assertEqual(a["zero_result_rate"],0.5)
    def test_analytics_clicks(self):
        self.e.search("wireless"); self.e.analytics.record_click("wireless","p001",0)
        self.assertEqual(self.e.analytics.click_through_rate(),1.0)
    def test_inventory_reserve_release(self):
        before=self.e.catalog.get("p001").stock
        self.e.inventory.reserve("p001",2,"r1"); self.assertEqual(self.e.catalog.get("p001").stock,before-2)
        self.e.inventory.release("r1"); self.assertEqual(self.e.catalog.get("p001").stock,before)
    def test_inventory_insufficient(self):
        with self.assertRaises(InventoryError): self.e.inventory.reserve("p001",99999,"r2")
    def test_inventory_low_stock(self):
        self.assertTrue(all(p.stock<=10 for p in self.e.inventory.low_stock(10)))
    def test_report_markdown(self):
        md=report_markdown(self.e); self.assertIn("Categories",md); self.assertIn("Audio",md)
    def test_report_json(self):
        self.assertEqual(json.loads(report_json(self.e))["products"],30)
    def test_catalog_report_avg(self):
        self.assertGreater(catalog_report(self.e)["avg_price_cents"],0)
