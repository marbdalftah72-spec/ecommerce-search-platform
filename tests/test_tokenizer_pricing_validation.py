import unittest
from ecommerce_search.tokenizer import tokenize, stem, normalize, levenshtein, ngrams
from ecommerce_search.pricing import format_price, apply_discount, apply_tax, price_band, bulk_discount_percent
from ecommerce_search.validation import validate_product, validate_query, validate_pagination, sanitize_text
from ecommerce_search.models import Product
from ecommerce_search.errors import ValidationError
from ecommerce_search.config import SearchConfig

def make(**kw):
    d=dict(id="p1",sku="SKU-1",name="Red Shoes",brand="StrideX",category="Footwear",price_cents=1000)
    d.update(kw); return Product(**d)

class TestTokenizer(unittest.TestCase):
    def test_lowercase(self): self.assertEqual(tokenize("Wireless HEADPHONES"),["wireless","headphone"])
    def test_stopwords(self): self.assertEqual(tokenize("the red shoes",frozenset({"the"})),["red","shoe"])
    def test_stem_ing(self): self.assertEqual(stem("running"),"runn")
    def test_stem_short(self): self.assertEqual(stem("red"),"red")
    def test_normalize_accents(self): self.assertEqual(normalize("Café"),"cafe")
    def test_levenshtein(self): self.assertEqual(levenshtein("kitten","sitting"),3)
    def test_levenshtein_same(self): self.assertEqual(levenshtein("abc","abc"),0)
    def test_ngrams(self): self.assertEqual(ngrams(["a","b","c"]),["a b","b c"])
    def test_numbers_kept(self): self.assertIn("4k",tokenize("4K monitor"))

class TestPricing(unittest.TestCase):
    def test_format(self): self.assertEqual(format_price(12999),"$129.99")
    def test_format_eur(self): self.assertTrue(format_price(500,"EUR").endswith("5.00"))
    def test_discount(self): self.assertEqual(apply_discount(10000,25),7500)
    def test_tax(self): self.assertEqual(apply_tax(10000,10),11000)
    def test_band_low(self): self.assertEqual(price_band(500),"under_10")
    def test_band_high(self): self.assertEqual(price_band(99999),"500_plus")
    def test_bulk(self): self.assertEqual(bulk_discount_percent(10),10.0)
    def test_bulk_none(self): self.assertEqual(bulk_discount_percent(1),0.0)
    def test_effective_price(self): self.assertEqual(make(discount_percent=10).effective_price_cents,900)

class TestValidation(unittest.TestCase):
    def test_valid(self): self.assertTrue(validate_product(make()))
    def test_bad_sku(self):
        with self.assertRaises(ValidationError): validate_product(make(sku="x"))
    def test_negative_price(self):
        with self.assertRaises(ValidationError): validate_product(make(price_cents=-1))
    def test_bad_rating(self):
        with self.assertRaises(ValidationError): validate_product(make(rating=9))
    def test_empty_name(self):
        with self.assertRaises(ValidationError): validate_product(make(name=""))
    def test_query_too_long(self):
        with self.assertRaises(ValidationError): validate_query(" ".join(["a"]*20))
    def test_pagination(self):
        with self.assertRaises(ValidationError): validate_pagination(0,10)
    def test_sanitize(self): self.assertEqual(sanitize_text("  a   b "), "a b")
    def test_config_valid(self): self.assertTrue(SearchConfig().validate())
    def test_config_invalid(self):
        with self.assertRaises(ValueError): SearchConfig(bm25_b=2).validate()
