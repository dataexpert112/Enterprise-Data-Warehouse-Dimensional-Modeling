import argparse
import csv
import random
from datetime import date, datetime, timedelta, timezone
from pathlib import Path


TABLE_COLUMNS = {
    "customers": ["customer_id","first_name","last_name","email","phone","gender","date_of_birth","city","state","country","postal_code","customer_segment","registration_date","updated_at"],
    "orders": ["order_id","customer_id","store_id","order_date","order_status","payment_status","shipping_status","subtotal","discount_amount","tax_amount","shipping_amount","total_amount","updated_at"],
    "order_items": ["order_item_id","order_id","product_id","quantity","unit_price","discount_amount","line_total"],
    "products": ["product_id","product_name","category_id","subcategory_id","brand","supplier_id","unit_cost","selling_price","product_status","updated_at"],
    "categories": ["category_id","category_name","department_name"],
    "payments": ["payment_id","order_id","payment_method","payment_amount","payment_status","transaction_date"],
    "inventory": ["inventory_id","product_id","warehouse_id","available_quantity","reserved_quantity","damaged_quantity","snapshot_date"],
    "stores": ["store_id","store_name","city","state","country","region","store_type"],
    "warehouses": ["warehouse_id","warehouse_name","city","state","country","warehouse_type"],
    "shipments": ["shipment_id","order_id","warehouse_id","shipping_date","delivery_date","shipment_status","shipping_method"],
}


def write_csv(path: Path, columns: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def generate(output: Path, customer_count: int, order_count: int, seed: int) -> dict[str, int]:
    random.seed(seed)
    first_names = ["Avery","Mateo","Sofia","Noah","Emma","Liam","Mia","Lucas","Zoe","Ethan"]
    last_names = ["Patel","Garcia","Kim","Smith","Johnson","Brown","Martinez","Davis","Wilson","Lee"]
    cities = [("New York","NY","United States","East"),("Dallas","TX","United States","South"),("Chicago","IL","United States","Central"),("Toronto","ON","Canada","North"),("London","ENG","United Kingdom","Europe")]
    categories = [
        (1,"Electronics","Technology"),(2,"Home","Home & Living"),(3,"Apparel","Fashion"),
        (4,"Beauty","Health & Beauty"),(5,"Sports","Outdoor"),
    ]
    stores = [
        {"store_id": i+1,"store_name":f"Store {i+1}","city":city,"state":state,"country":country,"region":region,"store_type":"Hybrid"}
        for i,(city,state,country,region) in enumerate(cities)
    ]
    warehouses = [
        {"warehouse_id": i+1,"warehouse_name":f"Distribution Center {i+1}","city":city,"state":state,"country":country,"warehouse_type":"Regional"}
        for i,(city,state,country,region) in enumerate(cities)
    ]

    customers = []
    for customer_id in range(1, customer_count + 1):
        city,state,country,_ = random.choice(cities)
        dob = date(1968 + random.randint(0,35), random.randint(1,12), random.randint(1,28))
        registration = date(2023,1,1) + timedelta(days=random.randint(0,730))
        segment = random.choice(["Consumer","Small Business","Premium"])
        customers.append({
            "customer_id":customer_id,"first_name":random.choice(first_names),"last_name":random.choice(last_names),
            "email":f"customer{customer_id}@example.com","phone":f"+1-555-{customer_id:04d}",
            "gender":random.choice(["Female","Male","Non-binary"]),
            "date_of_birth":dob,"city":city,"state":state,"country":country,
            "postal_code":f"{10000+customer_id:05d}","customer_segment":segment,
            "registration_date":registration,"updated_at":datetime.combine(registration,datetime.min.time(),tzinfo=timezone.utc)
        })

    products = []
    for product_id in range(1, 101):
        category_id = (product_id - 1) % len(categories) + 1
        unit_cost = round(random.uniform(8,120),2)
        products.append({
            "product_id":product_id,"product_name":f"{random.choice(['Pro','Elite','Classic','Smart'])} {random.choice(['Widget','Kit','Set','Bundle'])} {product_id}",
            "category_id":category_id,"subcategory_id":category_id*10+((product_id-1)%4+1),
            "brand":random.choice(["Northstar","Pioneer","Evergreen","Summit"]),
            "supplier_id":1+(product_id-1)%12,"unit_cost":unit_cost,
            "selling_price":round(unit_cost*random.uniform(1.35,2.1),2),
            "product_status":"Active" if product_id != 100 else "Discontinued",
            "updated_at":"2026-10-01T00:00:00Z"
        })

    orders, order_items, payments, shipments = [], [], [], []
    item_id = 1
    base = datetime(2024,1,1,tzinfo=timezone.utc)
    for order_id in range(1, order_count + 1):
        customer_id = random.randint(1, customer_count)
        store_id = random.randint(1, len(stores))
        ordered = base + timedelta(days=random.randint(0,820), hours=random.randint(0,23))
        item_count = random.randint(1,5)
        subtotal = 0.0
        for _ in range(item_count):
            product = random.choice(products)
            quantity = random.randint(1,4)
            unit_price = product["selling_price"]
            discount = round(unit_price*quantity*random.choice([0,0,0.05,0.10]),2)
            line_total = round(unit_price*quantity-discount,2)
            subtotal += line_total
            order_items.append({"order_item_id":item_id,"order_id":order_id,"product_id":product["product_id"],
                                "quantity":quantity,"unit_price":unit_price,"discount_amount":discount,"line_total":line_total})
            item_id += 1
        discount = round(subtotal*0.02,2)
        tax = round((subtotal-discount)*0.0825,2)
        shipping = round(random.choice([0,4.99,7.99,12.99]),2)
        total = round(subtotal-discount+tax+shipping,2)
        status = random.choice(["Completed","Completed","Completed","Processing","Shipped","Cancelled"])
        payment_status = "Paid" if status != "Cancelled" else "Refunded"
        shipping_status = "Delivered" if status=="Completed" else ("In Transit" if status=="Shipped" else "Pending")
        orders.append({"order_id":order_id,"customer_id":customer_id,"store_id":store_id,
                       "order_date":ordered.isoformat(),"order_status":status,"payment_status":payment_status,
                       "shipping_status":shipping_status,"subtotal":round(subtotal,2),"discount_amount":discount,
                       "tax_amount":tax,"shipping_amount":shipping,"total_amount":total,
                       "updated_at":(ordered+timedelta(days=3)).isoformat()})
        payments.append({"payment_id":order_id,"order_id":order_id,
                         "payment_method":random.choice(["Credit Card","Debit Card","PayPal","Bank Transfer"]),
                         "payment_amount":total,"payment_status":"Captured" if payment_status=="Paid" else "Refunded",
                         "transaction_date":(ordered+timedelta(hours=1)).isoformat()})
        if status != "Cancelled":
            shipping_date = ordered.date()+timedelta(days=random.randint(1,2))
            delivery_date = shipping_date+timedelta(days=random.randint(1,5))
            shipments.append({"shipment_id":order_id,"order_id":order_id,"warehouse_id":random.randint(1,5),
                              "shipping_date":shipping_date,"delivery_date":delivery_date,
                              "shipment_status":"Delivered" if status=="Completed" else "In Transit",
                              "shipping_method":random.choice(["Ground","Express","Two-Day"])})

    inventory = []
    inventory_id = 1
    for snapshot_day in range(30):
        snapshot = (date(2026,9,1)+timedelta(days=snapshot_day)).isoformat()
        for product_id in range(1,101):
            for warehouse_id in range(1,6):
                if (inventory_id % 7) == 0:
                    inventory_id += 1
                    continue
                available = random.randint(0,500)
                inventory.append({"inventory_id":inventory_id,"product_id":product_id,"warehouse_id":warehouse_id,
                                  "available_quantity":available,"reserved_quantity":random.randint(0,50),
                                  "damaged_quantity":random.randint(0,5),"snapshot_date":snapshot})
                inventory_id += 1

    table_rows = {
        "customers":customers,"orders":orders,"order_items":order_items,"products":products,
        "categories":[{"category_id":i,"category_name":n,"department_name":d} for i,n,d in categories],
        "payments":payments,"inventory":inventory,"stores":stores,"warehouses":warehouses,"shipments":shipments,
    }
    for table, rows in table_rows.items():
        write_csv(output/f"{table}.csv", TABLE_COLUMNS[table], rows)
    return {table:len(rows) for table,rows in table_rows.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="data/raw")
    parser.add_argument("--customers", type=int, default=500)
    parser.add_argument("--orders", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    counts = generate(Path(args.output), args.customers, args.orders, args.seed)
    print(counts)
