"""Generate >= 10,000 E-Commerce Single-Table items for DynamoDB seeding."""

import argparse
import json
import os
import random
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any

from schema_config import CATEGORIES, ORDER_STATUSES

FIRST_NAMES = ("Nguyen", "Tran", "Le", "Pham", "Hoang", "Huynh", "Phan", "Vu", "Vo", "Dang")
MIDDLE_NAMES = ("Van", "Thi", "Minh", "Quoc", "Gia", "Hoai", "Thanh", "Ngoc", "Anh", "Duc")
LAST_NAMES = ("An", "Binh", "Cuong", "Dung", "Hai", "Huy", "Khanh", "Linh", "Nam", "Phuong", "Trang", "Vinh")
CITIES = ("TP.HCM", "Ha Noi", "Da Nang", "Can Tho", "Bien Hoa", "Nha Trang", "Hue", "Vung Tau")
PRODUCT_ADJECTIVES = ("Pro", "Ultra", "Lite", "Gaming", "Wireless", "Compact", "Studio", "Plus")


def _iso_ts(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def generate_ecommerce_items(
    num_customers: int = 500,
    num_products: int = 500,
    num_orders: int = 2500,
    seed: int = 42,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Build Single-Table items for Customers, Products, Orders, and OrderItems."""
    rng = random.Random(seed)
    base_time = datetime(2026, 10, 1, 0, 0, 0, tzinfo=timezone.utc)
    items: list[dict[str, Any]] = []

    # 1. Customers
    customers: list[dict[str, Any]] = []
    for idx in range(1, num_customers + 1):
        cid = f"C{idx:04d}"
        full_name = f"{rng.choice(FIRST_NAMES)} {rng.choice(MIDDLE_NAMES)} {rng.choice(LAST_NAMES)}"
        email = f"customer{idx:04d}@example.com"
        created_at = _iso_ts(base_time + timedelta(minutes=idx * 15))
        item = {
            "PK": f"CUST#{cid}",
            "SK": "PROFILE",
            "EntityType": "Customer",
            "CustomerID": cid,
            "FullName": full_name,
            "Email": email,
            "Phone": f"09{rng.randint(10000000, 99999999)}",
            "Address": f"{rng.randint(1, 500)} Duong so {rng.randint(1, 30)}, {rng.choice(CITIES)}",
            "CreatedAt": created_at,
            "GSI1PK": f"EMAIL#{email}",
            "GSI1SK": f"CUST#{cid}",
        }
        customers.append(item)
        items.append(item)

    # 2. Products (with embedded CategoryID and CategoryName)
    products: list[dict[str, Any]] = []
    for idx in range(1, num_products + 1):
        pid = f"P{idx:04d}"
        cat_id, cat_name = CATEGORIES[(idx - 1) % len(CATEGORIES)]
        price = Decimal(str(rng.randrange(150_000, 15_000_000, 50_000)))
        created_at = _iso_ts(base_time + timedelta(hours=idx))
        product_name = f"{cat_name.split()[0]} {rng.choice(PRODUCT_ADJECTIVES)} {idx:04d}"
        item = {
            "PK": f"PROD#{pid}",
            "SK": "METADATA",
            "EntityType": "Product",
            "ProductID": pid,
            "CategoryID": cat_id,
            "CategoryName": cat_name,
            "ProductName": product_name,
            "Description": f"San pham chinh hang {product_name} thuoc danh muc {cat_name}.",
            "Price": price,
            "StockQuantity": rng.randint(10, 500),
            "CreatedAt": created_at,
            "GSI1PK": f"CAT#{cat_id}",
            "GSI1SK": f"PROD#{created_at}#{pid}",
            "GSI2PK": "ENTITY#PRODUCT",
            "GSI2SK": f"{created_at}#{pid}",
        }
        products.append(item)
        items.append(item)

    # 3. Orders and OrderItems (2 to 4 items per order -> ~7,500 OrderItems)
    order_item_count = 0
    for idx in range(1, num_orders + 1):
        oid = f"O{idx:05d}"
        cust = customers[(idx - 1) % num_customers]
        status = ORDER_STATUSES[(idx - 1) % len(ORDER_STATUSES)]
        created_at = _iso_ts(base_time + timedelta(minutes=idx * 35))
        chosen_products = rng.sample(products, k=rng.randint(2, 4))

        total_amount = Decimal("0")
        order_subitems: list[dict[str, Any]] = []
        for prod in chosen_products:
            qty = rng.randint(1, 3)
            unit_price: Decimal = prod["Price"]
            subtotal = unit_price * qty
            total_amount += subtotal
            order_subitems.append(
                {
                    "PK": f"ORD#{oid}",
                    "SK": f"ITEM#{prod['ProductID']}",
                    "EntityType": "OrderItem",
                    "OrderID": oid,
                    "ProductID": prod["ProductID"],
                    "ProductName": prod["ProductName"],
                    "Quantity": qty,
                    "UnitPrice": unit_price,
                    "Subtotal": subtotal,
                }
            )
            order_item_count += 1

        order_meta = {
            "PK": f"ORD#{oid}",
            "SK": "METADATA",
            "EntityType": "Order",
            "OrderID": oid,
            "CustomerID": cust["CustomerID"],
            "OrderStatus": status,
            "TotalAmount": total_amount,
            "ShippingAddress": cust["Address"],
            "CreatedAt": created_at,
            "UpdatedAt": created_at,
            "GSI1PK": f"CUST#{cust['CustomerID']}",
            "GSI1SK": f"ORD#{created_at}#{oid}",
            "GSI2PK": f"STATUS#{status}",
            "GSI2SK": f"ORD#{created_at}#{oid}",
        }
        items.append(order_meta)
        items.extend(order_subitems)

    counts = {
        "Customer": num_customers,
        "Product": num_products,
        "Order": num_orders,
        "OrderItem": order_item_count,
        "Total": len(items),
    }
    return items, counts


def _decimal_default(obj: Any) -> Any:
    if isinstance(obj, Decimal):
        return str(obj)
    raise TypeError(f"Object of type {type(obj)} is not JSON serializable")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate >= 10,000 E-Commerce items.")
    parser.add_argument("--out", default=os.path.join("data", "seed_items.json"), help="Output JSON path.")
    parser.add_argument("--customers", type=int, default=500)
    parser.add_argument("--products", type=int, default=500)
    parser.add_argument("--orders", type=int, default=2500)
    args = parser.parse_args()

    items, counts = generate_ecommerce_items(args.customers, args.products, args.orders)
    out_dir = os.path.dirname(args.out)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(items, fh, ensure_ascii=False, default=_decimal_default)

    print(f"Generated dataset saved to {args.out}")
    print(f"Summary: {counts}")


if __name__ == "__main__":
    main()
