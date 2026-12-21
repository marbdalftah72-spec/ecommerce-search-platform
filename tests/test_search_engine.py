import unittest
from ecommerce_search import SearchEngine, Product, SearchFilters, demo_products
from ecommerce_search.errors import DuplicateError, NotFoundError, QueryError

class EngineCase(unittest.TestCase):
    def setUp(self):
        self.e=SearchEngine(); self.e.add_products(demo_products())

class TestSearch(EngineCase):
    def test_demo_loaded(self): self.assertEqual(len(self.e.catalog),30)
    def test_search_wireless(self):
        r=self.e.search("wireless"); self.assertGreater(r.total,2)
    def test_top_hit_headphones(self):
        r=self.e.search("wireless headphones"); self.assertEqual(r.hits[0].product.id,"p001")
    def test_empty_query_browses_all(self):
        self.assertEqual(self.e.search("").total,30)
    def test_no_results_suggests(self):
        r=self.e.search("hedphones"); self.assertEqual(r.total,0); self.assertTrue(r.suggestions)
    def test_category_filter(self):
        r=self.e.search("",filters=SearchFilters(categories=["Audio"]))
        self.assertTrue(all(h.product.category=="Audio" for h in r.hits)); self.assertGreater(r.total,0)
    def test_brand_filter(self):
        r=self.e.search("",filters=SearchFilters(brands=["AudioMax"]))
        self.assertTrue(all(h.product.brand=="AudioMax" for h in r.hits))
    def test_price_filter(self):
        r=self.e.search("",filters=SearchFilters(max_price_cents=2000))
        self.assertTrue(all(h.product.effective_price_cents<=2000 for h in r.hits))
    def test_rating_filter(self):
        r=self.e.search("",filters=SearchFilters(min_rating=4.8))
        self.assertTrue(all(h.product.rating>=4.8 for h in r.hits))
    def test_sort_price_asc(self):
        r=self.e.search("",sort="price_asc",page_size=30)
        prices=[h.product.effective_price_cents for h in r.hits]
        self.assertEqual(prices,sorted(prices))
    def test_sort_rating(self):
        r=self.e.search("",sort="rating",page_size=30)
        ratings=[h.product.rating for h in r.hits]; self.assertEqual(ratings,sorted(ratings,reverse=True))
    def test_pagination(self):
        r1=self.e.search("",page=1,page_size=10); r2=self.e.search("",page=2,page_size=10)
        self.assertEqual(len(r1.hits),10); self.assertNotEqual(r1.hits[0].product.id,r2.hits[0].product.id)
        self.assertEqual(r1.total_pages,3)
    def test_facets_present(self):
        r=self.e.search("wireless"); self.assertIn("category",r.facets); self.assertIn("brand",r.facets)
    def test_bad_sort(self):
        with self.assertRaises(QueryError): self.e.search("x",sort="bogus")
    def test_autocomplete(self):
        self.assertTrue(any(s.startswith("wire") for s in self.e.autocomplete("wire")))
    def test_autocomplete_empty(self): self.assertEqual(self.e.autocomplete(""),[])
    def test_similar_excludes_self(self):
        sims=self.e.similar("p001"); self.assertTrue(sims); self.assertNotIn("p001",[p.id for p in sims])
    def test_recommend(self): self.assertEqual(len(self.e.recommend(5)),5)
    def test_recommend_category(self):
        self.assertTrue(all(p.category=="Audio" for p in self.e.recommend(10,"Audio")))
    def test_duplicate_rejected(self):
        with self.assertRaises(DuplicateError): self.e.add_product(demo_products()[0])
    def test_remove(self):
        self.e.remove_product("p001"); self.assertEqual(self.e.search("headphones").total,0)
    def test_remove_missing(self):
        with self.assertRaises(NotFoundError): self.e.remove_product("nope")
    def test_update_reindexes(self):
        p=self.e.catalog.get("p001"); p.name="Quantum Zebra Device"; self.e.update_product(p)
        self.assertGreaterEqual(self.e.search("zebra").total,1)
    def test_stats(self):
        s=self.e.stats(); self.assertEqual(s["products"],30); self.assertGreater(s["index"]["terms"],50)
    def test_in_stock_filter(self):
        p=self.e.catalog.get("p001"); p.stock=0; self.e.update_product(p)
        r=self.e.search("headphones",filters=SearchFilters(in_stock_only=True))
        self.assertEqual(r.total,0)
    def test_result_to_dict(self):
        d=self.e.search("wireless").to_dict(); self.assertIn("hits",d); self.assertIn("_score",d["hits"][0])
