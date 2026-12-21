def format_price(cents, currency="USD"):
    symbols={"USD":"$","EUR":"€","GBP":"£","EGP":"E£"}
    sign="-" if cents<0 else ""
    cents=abs(int(cents))
    return f"{sign}{symbols.get(currency,currency+' ')}{cents//100}.{cents%100:02d}"

def apply_discount(cents, percent):
    if not 0 <= percent <= 100: raise ValueError("percent")
    return int(round(cents*(1-percent/100)))

def apply_tax(cents, tax_percent):
    if tax_percent < 0: raise ValueError("tax")
    return int(round(cents*(1+tax_percent/100)))

def price_band(cents):
    bands=[(1000,"under_10"),(2500,"10_25"),(5000,"25_50"),(10000,"50_100"),
           (25000,"100_250"),(50000,"250_500")]
    for limit,label in bands:
        if cents < limit: return label
    return "500_plus"

def bulk_discount_percent(quantity):
    if quantity>=100: return 20.0
    if quantity>=50: return 15.0
    if quantity>=10: return 10.0
    if quantity>=5: return 5.0
    return 0.0
