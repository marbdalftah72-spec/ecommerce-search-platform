from .models import Product
_CATALOG=[
 ("Wireless Noise Cancelling Headphones","AudioMax","Audio",12999,4.8,2310,40,["wireless","bluetooth","headphones","noise cancelling"]),
 ("Bluetooth Portable Speaker","AudioMax","Audio",4999,4.6,1820,85,["bluetooth","speaker","portable"]),
 ("Mechanical Gaming Keyboard","KeyForge","Computers",8999,4.7,3400,60,["keyboard","gaming","mechanical","rgb"]),
 ("Ergonomic Wireless Mouse","KeyForge","Computers",3499,4.5,5100,120,["mouse","wireless","ergonomic"]),
 ("Ultra Thin Laptop 14 inch","NovaBook","Computers",89900,4.9,940,15,["laptop","ultrabook","ssd"]),
 ("4K Monitor 27 inch","ViewPro","Computers",32999,4.7,760,22,["monitor","4k","display"]),
 ("Smart Watch Series 5","PulseFit","Wearables",19999,4.6,4200,70,["watch","fitness","smart"]),
 ("Fitness Tracker Band","PulseFit","Wearables",3999,4.3,6100,200,["fitness","tracker","band"]),
 ("Running Shoes Air Flex","StrideX","Footwear",11999,4.8,2900,55,["running","shoes","sport"]),
 ("Trail Hiking Boots","StrideX","Footwear",14999,4.7,1100,30,["hiking","boots","outdoor"]),
 ("Cotton Hoodie","UrbanThread","Apparel",4499,4.4,800,150,["hoodie","cotton","casual"]),
 ("Waterproof Jacket","NorthPeak","Apparel",12999,4.8,640,35,["jacket","waterproof","outdoor"]),
 ("Stainless Steel Water Bottle","HydraGo","Home",1999,4.6,9200,300,["bottle","steel","hydration"]),
 ("Ceramic Dinner Set 16 Piece","CasaLine","Home",6999,4.5,430,45,["ceramic","dinner","kitchen"]),
 ("Air Fryer XL","KitchenPro","Home",9999,4.7,3800,38,["air fryer","kitchen","cooking"]),
 ("Espresso Maker","KitchenPro","Home",24999,4.8,1250,18,["espresso","coffee","kitchen"]),
 ("Yoga Mat Pro","FlexCore","Fitness",2999,4.5,2100,90,["yoga","mat","fitness"]),
 ("Adjustable Dumbbell Set","FlexCore","Fitness",17999,4.9,980,25,["dumbbell","weights","strength"]),
 ("Electric Toothbrush","DentaCare","Personal Care",5999,4.6,4700,110,["toothbrush","electric","dental"]),
 ("Hair Dryer Ionic","StyleLab","Personal Care",5499,4.4,1600,65,["hair","dryer","ionic"]),
 ("Smartphone X2 256GB","NovaPhone","Phones",69900,4.8,5300,48,["smartphone","5g","camera"]),
 ("Phone Case Shockproof","NovaPhone","Phones",1499,4.3,7800,400,["case","phone","protection"]),
 ("Wireless Earbuds Pro","AudioMax","Audio",7999,4.7,6600,95,["earbuds","wireless","bluetooth"]),
 ("Gaming Headset Surround","KeyForge","Audio",6999,4.5,1900,52,["gaming","headset","surround"]),
 ("Office Chair Ergonomic","SitWell","Furniture",22999,4.6,720,20,["chair","office","ergonomic"]),
 ("Standing Desk Electric","SitWell","Furniture",39999,4.8,540,12,["desk","standing","office"]),
 ("LED Desk Lamp","BrightHome","Home",2499,4.4,3300,140,["lamp","led","desk"]),
 ("Robot Vacuum Cleaner","CleanBot","Home",29999,4.7,2100,16,["robot","vacuum","cleaning"]),
 ("Mountain Bike 29 inch","TrailRide","Outdoors",54999,4.8,310,8,["bike","mountain","cycling"]),
 ("Camping Tent 4 Person","NorthPeak","Outdoors",15999,4.6,890,28,["tent","camping","outdoor"]),
]
def demo_products():
    out=[]
    for i,(name,brand,cat,price,rating,reviews,stock,tags) in enumerate(_CATALOG,1):
        out.append(Product(id=f"p{i:03d}",sku=f"SKU-{i:04d}",name=name,brand=brand,category=cat,
            description=f"{name} by {brand}. Quality {cat.lower()} product with {' '.join(tags)} features.",
            price_cents=price,rating=rating,review_count=reviews,stock=stock,tags=list(tags),
            attributes={"color":["black","white","blue"][i%3]},created_at=1700000000+i*86400))
    return out
