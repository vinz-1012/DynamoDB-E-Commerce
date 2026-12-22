"""Unit tests for Single-Table Lambda handlers and services (no DynamoDB scan allowed)."""

from __future__ import annotations

import copy
import json
import os
import sys
import types
import unittest
from decimal import Decimal
from typing import Any

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(REPO_ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)


def _install_boto3_stub_if_missing() -> None:
    """Install minimal boto3/botocore stubs only when running locally without boto3."""
    try:
        import boto3  # noqa: F401
        import botocore  # noqa: F401
        return
    except ModuleNotFoundError:
        pass

    class _Condition:
        def __init__(self, op: str, *args: Any) -> None:
            self.op = op
            self.args = args

        def __and__(self, other: "_Condition") -> "_Condition":
            return _Condition("AND", self, other)

    class _Key:
        def __init__(self, name: str) -> None:
            self.name = name

        def eq(self, val: Any) -> _Condition:
            return _Condition("eq", self.name, val)

        def begins_with(self, prefix: str) -> _Condition:
            return _Condition("begins_with", self.name, prefix)

        def between(self, low: Any, high: Any) -> _Condition:
            return _Condition("between", self.name, low, high)

    class _Attr:
        def __init__(self, name: str) -> None:
            self.name = name

        def exists(self) -> _Condition:
            return _Condition("exists", self.name)

        def not_exists(self) -> _Condition:
            return _Condition("not_exists", self.name)

    class _TypeSerializer:
        def serialize(self, value: Any) -> dict[str, Any]:
            if isinstance(value, bool):
                return {"BOOL": value}
            if isinstance(value, (int, Decimal)):
                return {"N": str(value)}
            if isinstance(value, str):
                return {"S": value}
            if isinstance(value, dict):
                return {"M": {k: self.serialize(v) for k, v in value.items()}}
            if isinstance(value, list):
                return {"L": [self.serialize(v) for v in value]}
            raise TypeError(f"Unsupported type in stub serializer: {type(value)}")

    class _ClientError(Exception):
        def __init__(self, error_response: dict[str, Any], operation_name: str = "") -> None:
            super().__init__(error_response.get("Error", {}).get("Message", "ClientError"))
            self.response = error_response
            self.operation_name = operation_name

    boto3_mod = types.ModuleType("boto3")
    boto3_mod.resource = lambda *_args, **_kwargs: types.SimpleNamespace(
        Table=lambda _name: types.SimpleNamespace(),
        meta=types.SimpleNamespace(client=types.SimpleNamespace()),
    )
    boto3_mod.client = lambda *_args, **_kwargs: types.SimpleNamespace()

    dynamodb_mod = types.ModuleType("boto3.dynamodb")
    conditions_mod = types.ModuleType("boto3.dynamodb.conditions")
    conditions_mod.Key = _Key
    conditions_mod.Attr = _Attr
    types_mod = types.ModuleType("boto3.dynamodb.types")
    types_mod.TypeSerializer = _TypeSerializer

    botocore_mod = types.ModuleType("botocore")
    exceptions_mod = types.ModuleType("botocore.exceptions")
    exceptions_mod.ClientError = _ClientError

    sys.modules["boto3"] = boto3_mod
    sys.modules["boto3.dynamodb"] = dynamodb_mod
    sys.modules["boto3.dynamodb.conditions"] = conditions_mod
    sys.modules["boto3.dynamodb.types"] = types_mod
    sys.modules["botocore"] = botocore_mod
    sys.modules["botocore.exceptions"] = exceptions_mod


_install_boto3_stub_if_missing()

from botocore.exceptions import ClientError  # noqa: E402
from handlers.customer_handler import lambda_handler as customer_handler  # noqa: E402  # type: ignore
from handlers.order_handler import lambda_handler as order_handler  # noqa: E402  # type: ignore
from handlers.product_handler import lambda_handler as product_handler  # noqa: E402  # type: ignore
from utils.decimal_encoder import DecimalEncoder  # noqa: E402  # type: ignore


def _deserialize_av(av: dict[str, Any]) -> Any:
    if "S" in av:
        return av["S"]
    if "N" in av:
        num = av["N"]
        return Decimal(num) if "." in num else int(num)
    if "BOOL" in av:
        return av["BOOL"]
    if "M" in av:
        return {k: _deserialize_av(v) for k, v in av["M"].items()}
    if "L" in av:
        return [_deserialize_av(v) for v in av["L"]]
    raise ValueError(f"Unsupported AttributeValue: {av}")


def _eval_condition(cond: Any, item: dict[str, Any] | None) -> bool:
    """Evaluate boto3 Key/Attr condition trees (compatible with real boto3 and local stub)."""
    op = getattr(cond, "expression_operator", None)
    if op is not None:
        values = cond._values
        if op == "AND":
            return _eval_condition(values[0], item) and _eval_condition(values[1], item)
        attr_name = values[0].name
        val = item.get(attr_name) if item else None
        if op == "=":
            return val == values[1]
        if op == "begins_with":
            return isinstance(val, str) and val.startswith(values[1])
        if op == "BETWEEN":
            return val is not None and values[1] <= val <= values[2]
        if op == "attribute_exists":
            return item is not None and attr_name in item
        if op == "attribute_not_exists":
            return item is None or attr_name not in item
        raise ValueError(f"Unsupported boto3 condition op: {op}")

    # Stub condition fallback
    stub_op = cond.op
    if stub_op == "AND":
        return _eval_condition(cond.args[0], item) and _eval_condition(cond.args[1], item)
    attr_name = cond.args[0]
    val = item.get(attr_name) if item else None
    if stub_op == "eq":
        return val == cond.args[1]
    if stub_op == "begins_with":
        return isinstance(val, str) and val.startswith(cond.args[1])
    if stub_op == "between":
        return val is not None and cond.args[1] <= val <= cond.args[2]
    if stub_op == "exists":
        return item is not None and attr_name in item
    if stub_op == "not_exists":
        return item is None or attr_name not in item
    raise ValueError(f"Unsupported stub condition op: {stub_op}")


class FakeDynamoTable:
    """In-memory Single-Table simulator supporting GetItem, PutItem, UpdateItem, Query (no Scan)."""

    def __init__(self, table_name: str = "EcommerceSingleTable") -> None:
        self.table_name = table_name
        self.items: dict[tuple[str, str], dict[str, Any]] = {}

    def seed(self, item: dict[str, Any]) -> None:
        self.items[(item["PK"], item["SK"])] = copy.deepcopy(item)

    def scan(self, *_args: Any, **_kwargs: Any) -> None:
        raise AssertionError("table.scan() is strictly forbidden!")

    def get_item(self, Key: dict[str, str]) -> dict[str, Any]:
        item = self.items.get((Key["PK"], Key["SK"]))
        return {"Item": copy.deepcopy(item)} if item else {}

    def put_item(self, Item: dict[str, Any], ConditionExpression: Any = None) -> dict[str, Any]:
        key = (Item["PK"], Item["SK"])
        existing = self.items.get(key)
        if ConditionExpression is not None and not _eval_condition(ConditionExpression, existing):
            raise ClientError(
                {"Error": {"Code": "ConditionalCheckFailedException", "Message": "Condition failed"}},
                "PutItem",
            )
        self.items[key] = copy.deepcopy(Item)
        return {}

    def update_item(
        self,
        Key: dict[str, str],
        UpdateExpression: str,
        ExpressionAttributeValues: dict[str, Any],
        ConditionExpression: Any = None,
        ReturnValues: str = "NONE",
    ) -> dict[str, Any]:
        key = (Key["PK"], Key["SK"])
        existing = self.items.get(key)
        if ConditionExpression is not None and not _eval_condition(ConditionExpression, existing):
            raise ClientError(
                {"Error": {"Code": "ConditionalCheckFailedException", "Message": "Condition failed"}},
                "UpdateItem",
            )
        if existing is None:
            existing = {"PK": Key["PK"], "SK": Key["SK"]}

        assert UpdateExpression.startswith("SET ")
        assignments = [part.strip() for part in UpdateExpression[4:].split(",")]
        for assign in assignments:
            field, placeholder = [p.strip() for p in assign.split("=", 1)]
            existing[field] = copy.deepcopy(ExpressionAttributeValues[placeholder])

        self.items[key] = existing
        if ReturnValues == "ALL_NEW":
            return {"Attributes": copy.deepcopy(existing)}
        return {}

    def query(
        self,
        KeyConditionExpression: Any,
        IndexName: str | None = None,
        ScanIndexForward: bool = True,
        Limit: int | None = None,
        ExclusiveStartKey: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if IndexName == "GSI1":
            pk_attr, sk_attr = "GSI1PK", "GSI1SK"
        elif IndexName == "GSI2":
            pk_attr, sk_attr = "GSI2PK", "GSI2SK"
        else:
            pk_attr, sk_attr = "PK", "SK"

        matched = [
            copy.deepcopy(it)
            for it in self.items.values()
            if pk_attr in it and sk_attr in it and _eval_condition(KeyConditionExpression, it)
        ]
        matched.sort(key=lambda it: (it[pk_attr], it[sk_attr], it["PK"], it["SK"]), reverse=not ScanIndexForward)

        if ExclusiveStartKey:
            start_tuple = (
                ExclusiveStartKey.get(pk_attr, ""),
                ExclusiveStartKey.get(sk_attr, ""),
                ExclusiveStartKey["PK"],
                ExclusiveStartKey["SK"],
            )
            if ScanIndexForward:
                matched = [
                    it for it in matched
                    if (it[pk_attr], it[sk_attr], it["PK"], it["SK"]) > start_tuple
                ]
            else:
                matched = [
                    it for it in matched
                    if (it[pk_attr], it[sk_attr], it["PK"], it["SK"]) < start_tuple
                ]

        last_evaluated_key = None
        if Limit is not None and len(matched) > Limit:
            matched = matched[:Limit]
            tail = matched[-1]
            last_evaluated_key = {"PK": tail["PK"], "SK": tail["SK"]}
            if IndexName:
                last_evaluated_key[pk_attr] = tail[pk_attr]
                last_evaluated_key[sk_attr] = tail[sk_attr]

        resp: dict[str, Any] = {"Items": matched}
        if last_evaluated_key:
            resp["LastEvaluatedKey"] = last_evaluated_key
        return resp


class FakeDynamoClient:
    """In-memory simulator for client.transact_write_items with atomic rollback."""

    def __init__(self, table: FakeDynamoTable) -> None:
        self.table = table

    def transact_write_items(self, TransactItems: list[dict[str, Any]]) -> dict[str, Any]:
        snapshot = copy.deepcopy(self.table.items)
        try:
            for action in TransactItems:
                if "ConditionCheck" in action:
                    cc = action["ConditionCheck"]
                    key = {k: _deserialize_av(v) for k, v in cc["Key"].items()}
                    existing = self.table.items.get((key["PK"], key["SK"]))
                    if cc["ConditionExpression"] == "attribute_exists(PK)" and not existing:
                        raise ClientError(
                            {"Error": {"Code": "TransactionCanceledException", "Message": "Missing customer"}},
                            "TransactWriteItems",
                        )

                elif "Update" in action:
                    upd = action["Update"]
                    key = {k: _deserialize_av(v) for k, v in upd["Key"].items()}
                    existing = self.table.items.get((key["PK"], key["SK"]))
                    qty = _deserialize_av(upd["ExpressionAttributeValues"][":qty"])
                    if not existing or int(existing.get("StockQuantity", 0)) < qty:
                        raise ClientError(
                            {
                                "Error": {"Code": "TransactionCanceledException", "Message": "Insufficient stock"},
                                "CancellationReasons": [{"Code": "ConditionalCheckFailed", "Message": "Stock low"}],
                            },
                            "TransactWriteItems",
                        )
                    existing["StockQuantity"] = int(existing["StockQuantity"]) - qty

                elif "Put" in action:
                    put = action["Put"]
                    item = {k: _deserialize_av(v) for k, v in put["Item"].items()}
                    pkey = (item["PK"], item["SK"])
                    if pkey in self.table.items:
                        raise ClientError(
                            {"Error": {"Code": "TransactionCanceledException", "Message": "Duplicate item"}},
                            "TransactWriteItems",
                        )
                    self.table.items[pkey] = item
        except Exception:
            self.table.items = snapshot
            raise
        return {}


class EcommerceLambdaTests(unittest.TestCase):
    """Verify AP-01..AP-10, writes, transactions, DecimalEncoder, and error codes."""

    def setUp(self) -> None:
        self.table = FakeDynamoTable()
        self.client = FakeDynamoClient(self.table)

        # Seed matching scripts/generate_data.py schema 100%
        self.table.seed(
            {
                "PK": "CUST#C0001",
                "SK": "PROFILE",
                "EntityType": "Customer",
                "CustomerID": "C0001",
                "FullName": "Nguyen Van An",
                "Email": "customer0001@example.com",
                "Phone": "0901234567",
                "Address": "10 Duong so 1, TP.HCM",
                "CreatedAt": "2026-10-01T00:15:00Z",
                "GSI1PK": "EMAIL#customer0001@example.com",
                "GSI1SK": "CUST#C0001",
            }
        )
        self.table.seed(
            {
                "PK": "PROD#P0001",
                "SK": "METADATA",
                "EntityType": "Product",
                "ProductID": "P0001",
                "CategoryID": "CAT01",
                "CategoryName": "Laptop & PC",
                "ProductName": "Laptop Pro 0001",
                "Description": "San pham chinh hang",
                "Price": Decimal("15000000"),
                "StockQuantity": Decimal("10"),
                "CreatedAt": "2026-10-01T01:00:00Z",
                "GSI1PK": "CAT#CAT01",
                "GSI1SK": "PROD#2026-10-01T01:00:00Z#P0001",
                "GSI2PK": "ENTITY#PRODUCT",
                "GSI2SK": "2026-10-01T01:00:00Z#P0001",
            }
        )
        self.table.seed(
            {
                "PK": "PROD#P0002",
                "SK": "METADATA",
                "EntityType": "Product",
                "ProductID": "P0002",
                "CategoryID": "CAT02",
                "CategoryName": "Ban phim & Chuot",
                "ProductName": "Ban phim Gaming 0002",
                "Description": "Ban phim co",
                "Price": Decimal("1200000.50"),
                "StockQuantity": Decimal("5"),
                "CreatedAt": "2026-10-02T01:00:00Z",
                "GSI1PK": "CAT#CAT02",
                "GSI1SK": "PROD#2026-10-02T01:00:00Z#P0002",
                "GSI2PK": "ENTITY#PRODUCT",
                "GSI2SK": "2026-10-02T01:00:00Z#P0002",
            }
        )
        self.table.seed(
            {
                "PK": "ORD#O00001",
                "SK": "METADATA",
                "EntityType": "Order",
                "OrderID": "O00001",
                "CustomerID": "C0001",
                "OrderStatus": "COMPLETED",
                "TotalAmount": Decimal("15000000"),
                "ShippingAddress": "10 Duong so 1, TP.HCM",
                "CreatedAt": "2026-10-15T08:00:00Z",
                "UpdatedAt": "2026-10-15T08:00:00Z",
                "GSI1PK": "CUST#C0001",
                "GSI1SK": "ORD#2026-10-15T08:00:00Z#O00001",
                "GSI2PK": "STATUS#COMPLETED",
                "GSI2SK": "ORD#2026-10-15T08:00:00Z#O00001",
            }
        )
        self.table.seed(
            {
                "PK": "ORD#O00001",
                "SK": "ITEM#P0001",
                "EntityType": "OrderItem",
                "OrderID": "O00001",
                "ProductID": "P0001",
                "ProductName": "Laptop Pro 0001",
                "Quantity": Decimal("1"),
                "UnitPrice": Decimal("15000000"),
                "Subtotal": Decimal("15000000"),
            }
        )

    def test_decimal_encoder(self) -> None:
        encoded = json.dumps({"int_dec": Decimal("10"), "frac_dec": Decimal("19.99")}, cls=DecimalEncoder)
        self.assertEqual(json.loads(encoded), {"int_dec": 10, "frac_dec": 19.99})

    def test_ap01_ap02_ap08_and_customer_writes(self) -> None:
        # AP-01: Get Customer by ID
        resp = customer_handler(
            {"requestContext": {"http": {"method": "GET"}}, "rawPath": "/customers/C0001", "pathParameters": {"customer_id": "C0001"}},
            table=self.table,
        )
        self.assertEqual(resp["statusCode"], 200)
        body = json.loads(resp["body"])
        self.assertEqual(body["data"]["CustomerID"], "C0001")
        self.assertNotIn("PK", body["data"])

        # AP-08: Find Customer by Email via GSI1
        resp = customer_handler(
            {"requestContext": {"http": {"method": "GET"}}, "rawPath": "/customers", "queryStringParameters": {"email": "customer0001@example.com"}},
            table=self.table,
        )
        self.assertEqual(resp["statusCode"], 200)
        self.assertEqual(json.loads(resp["body"])["data"]["CustomerID"], "C0001")

        # AP-02: Get Orders of Customer via GSI1
        resp = customer_handler(
            {"requestContext": {"http": {"method": "GET"}}, "rawPath": "/customers/C0001/orders", "pathParameters": {"customer_id": "C0001"}},
            table=self.table,
        )
        self.assertEqual(resp["statusCode"], 200)
        self.assertEqual(json.loads(resp["body"])["data"]["count"], 1)

        # POST /customers -> 201 Created, duplicate email -> 409 Conflict
        create_evt = {
            "requestContext": {"http": {"method": "POST"}},
            "rawPath": "/customers",
            "body": json.dumps({
                "customer_id": "C9901",
                "full_name": "Tran Thi B",
                "email": "b@example.com",
                "phone": "0909999888",
                "address": "99 Hai Ba Trung, Ha Noi",
            }),
        }
        resp = customer_handler(create_evt, table=self.table)
        self.assertEqual(resp["statusCode"], 201)
        dup_resp = customer_handler(create_evt, table=self.table)
        self.assertEqual(dup_resp["statusCode"], 409)

        # Missing query param on GET /customers -> 400 (never scan!)
        bad_resp = customer_handler(
            {"requestContext": {"http": {"method": "GET"}}, "rawPath": "/customers"},
            table=self.table,
        )
        self.assertEqual(bad_resp["statusCode"], 400)

    def test_ap05_ap06_ap09_and_product_writes(self) -> None:
        # AP-05: Get Product by ID
        resp = product_handler(
            {"requestContext": {"http": {"method": "GET"}}, "rawPath": "/products/P0001", "pathParameters": {"product_id": "P0001"}},
            table=self.table,
        )
        self.assertEqual(resp["statusCode"], 200)
        self.assertEqual(json.loads(resp["body"])["data"]["Price"], 15000000)

        # AP-06: Get Products by Category via GSI1
        resp = product_handler(
            {"requestContext": {"http": {"method": "GET"}}, "rawPath": "/products", "queryStringParameters": {"category_id": "CAT01"}},
            table=self.table,
        )
        self.assertEqual(resp["statusCode"], 200)
        data = json.loads(resp["body"])["data"]
        self.assertEqual(data["count"], 1)
        self.assertEqual(data["items"][0]["ProductID"], "P0001")

        # AP-09: Get Latest Products via GSI2 (newest first: P0002 before P0001)
        resp = product_handler(
            {"requestContext": {"http": {"method": "GET"}}, "rawPath": "/products", "queryStringParameters": {"limit": "20"}},
            table=self.table,
        )
        self.assertEqual(resp["statusCode"], 200)
        items = json.loads(resp["body"])["data"]["items"]
        self.assertEqual([it["ProductID"] for it in items], ["P0002", "P0001"])

        # POST /products and PATCH /products/{product_id}
        resp = product_handler(
            {
                "requestContext": {"http": {"method": "POST"}},
                "rawPath": "/products",
                "body": json.dumps({
                    "product_id": "P9901",
                    "category_id": "CAT03",
                    "product_name": "LG UltraGear",
                    "price": "7500000",
                    "stock_quantity": 25,
                }),
            },
            table=self.table,
        )
        self.assertEqual(resp["statusCode"], 201)
        self.assertEqual(json.loads(resp["body"])["data"]["CategoryName"], "Man hinh")

        upd = product_handler(
            {
                "requestContext": {"http": {"method": "PATCH"}},
                "rawPath": "/products/P9901",
                "pathParameters": {"product_id": "P9901"},
                "body": json.dumps({"price": "6990000", "stock_quantity": 20}),
            },
            table=self.table,
        )
        self.assertEqual(upd["statusCode"], 200)
        self.assertEqual(json.loads(upd["body"])["data"]["Price"], 6990000)

    def test_ap03_ap04_ap07_ap10_and_order_transactions(self) -> None:
        # AP-03 + AP-04: Get Order detail + items in 1 Query
        resp = order_handler(
            {"requestContext": {"http": {"method": "GET"}}, "rawPath": "/orders/O00001", "pathParameters": {"order_id": "O00001"}},
            table=self.table,
            client=self.client,
        )
        self.assertEqual(resp["statusCode"], 200)
        order_data = json.loads(resp["body"])["data"]
        self.assertEqual(order_data["OrderID"], "O00001")
        self.assertEqual(len(order_data["items"]), 1)

        # AP-04: Get Order items only
        resp = order_handler(
            {"requestContext": {"http": {"method": "GET"}}, "rawPath": "/orders/O00001/items", "pathParameters": {"order_id": "O00001"}},
            table=self.table,
            client=self.client,
        )
        self.assertEqual(resp["statusCode"], 200)
        self.assertEqual(json.loads(resp["body"])["data"]["count"], 1)

        # AP-07 & AP-10: Get COMPLETED Orders in Oct 2026 via GSI2
        resp = order_handler(
            {
                "requestContext": {"http": {"method": "GET"}},
                "rawPath": "/orders",
                "queryStringParameters": {
                    "status": "COMPLETED",
                    "start_date": "2026-10-01T00:00:00Z",
                    "end_date": "2026-10-31T23:59:59Z",
                },
            },
            table=self.table,
            client=self.client,
        )
        self.assertEqual(resp["statusCode"], 200)
        self.assertEqual(json.loads(resp["body"])["data"]["count"], 1)

        # POST /orders using TransactWriteItems (deducts stock atomically)
        resp = order_handler(
            {
                "requestContext": {"http": {"method": "POST"}},
                "rawPath": "/orders",
                "body": json.dumps({
                    "order_id": "O99001",
                    "customer_id": "C0001",
                    "items": [
                        {"product_id": "P0001", "quantity": 2},
                        {"product_id": "P0002", "quantity": 2},
                    ],
                }),
            },
            table=self.table,
            client=self.client,
        )
        self.assertEqual(resp["statusCode"], 201)
        created = json.loads(resp["body"])["data"]
        # 2 * 15,000,000 + 2 * 1,200,000.50 = 32,400,001
        self.assertEqual(created["TotalAmount"], 32400001)
        self.assertEqual(self.table.items[("PROD#P0001", "METADATA")]["StockQuantity"], 8)
        self.assertEqual(self.table.items[("PROD#P0002", "METADATA")]["StockQuantity"], 3)

        # Exceeding stock returns 409 Conflict
        resp_low = order_handler(
            {
                "requestContext": {"http": {"method": "POST"}},
                "rawPath": "/orders",
                "body": json.dumps({
                    "customer_id": "C0001",
                    "items": [{"product_id": "P0002", "quantity": 99}],
                }),
            },
            table=self.table,
            client=self.client,
        )
        self.assertEqual(resp_low["statusCode"], 409)

        # PATCH /orders/O99001/status updates OrderStatus and GSI2PK
        resp_status = order_handler(
            {
                "requestContext": {"http": {"method": "PATCH"}},
                "rawPath": "/orders/O99001/status",
                "pathParameters": {"order_id": "O99001"},
                "body": json.dumps({"order_status": "SHIPPED"}),
            },
            table=self.table,
            client=self.client,
        )
        self.assertEqual(resp_status["statusCode"], 200)
        self.assertEqual(self.table.items[("ORD#O99001", "METADATA")]["GSI2PK"], "STATUS#SHIPPED")

        # Verify AP-07 now finds O99001 under SHIPPED
        resp_shipped = order_handler(
            {
                "requestContext": {"http": {"method": "GET"}},
                "rawPath": "/orders",
                "queryStringParameters": {"status": "SHIPPED"},
            },
            table=self.table,
            client=self.client,
        )
        self.assertEqual(resp_shipped["statusCode"], 200)
        self.assertEqual(json.loads(resp_shipped["body"])["data"]["items"][0]["OrderID"], "O99001")

    def test_pagination_next_token(self) -> None:
        # Limit=1 on AP-09 returns P0002 with next_token, then P0001 on page 2.
        page1 = product_handler(
            {"requestContext": {"http": {"method": "GET"}}, "rawPath": "/products", "queryStringParameters": {"limit": "1"}},
            table=self.table,
        )
        self.assertEqual(page1["statusCode"], 200)
        d1 = json.loads(page1["body"])["data"]
        self.assertEqual(d1["items"][0]["ProductID"], "P0002")
        self.assertIsNotNone(d1["next_token"])

        page2 = product_handler(
            {
                "requestContext": {"http": {"method": "GET"}},
                "rawPath": "/products",
                "queryStringParameters": {"limit": "1", "next_token": d1["next_token"]},
            },
            table=self.table,
        )
        self.assertEqual(page2["statusCode"], 200)
        d2 = json.loads(page2["body"])["data"]
        self.assertEqual(d2["items"][0]["ProductID"], "P0001")
        self.assertIsNone(d2["next_token"])

    def test_lambda_test_events_json_is_valid_and_parses(self) -> None:
        events_path = os.path.join(REPO_ROOT, "tests", "lambda_test_events.json")
        with open(events_path, "r", encoding="utf-8") as fh:
            events = json.load(fh)
        for name, evt in events["customer_handler"].items():
            resp = customer_handler(evt, table=self.table)
            self.assertIn(resp["statusCode"], (200, 201), msg=f"customer {name}: {resp}")
        for name, evt in events["product_handler"].items():
            resp = product_handler(evt, table=self.table)
            self.assertIn(resp["statusCode"], (200, 201), msg=f"product {name}: {resp}")
        for name, evt in events["order_handler"].items():
            resp = order_handler(evt, table=self.table, client=self.client)
            self.assertIn(resp["statusCode"], (200, 201), msg=f"order {name}: {resp}")

    def test_strict_validation_errors_400(self) -> None:
        # Invalid email regex
        for bad_email in ("not-an-email", "a..b@example.com", "user@invalid"):
            resp = customer_handler(
                {
                    "requestContext": {"http": {"method": "POST"}},
                    "rawPath": "/customers",
                    "body": json.dumps({
                        "full_name": "Test User",
                        "email": bad_email,
                        "phone": "0909123456",
                        "address": "123 Le Loi",
                    }),
                },
                table=self.table,
            )
            self.assertEqual(resp["statusCode"], 400, msg=f"email={bad_email}")

        # Invalid phone
        resp_phone = customer_handler(
            {
                "requestContext": {"http": {"method": "POST"}},
                "rawPath": "/customers",
                "body": json.dumps({
                    "full_name": "Test User",
                    "email": "valid@example.com",
                    "phone": "123-abc",
                    "address": "123 Le Loi",
                }),
            },
            table=self.table,
        )
        self.assertEqual(resp_phone["statusCode"], 400)

        # Invalid ID containing '#' (Single-Table delimiter injection)
        resp_bad_id = customer_handler(
            {
                "requestContext": {"http": {"method": "GET"}},
                "rawPath": "/customers/C#001",
                "pathParameters": {"customer_id": "C#001"},
            },
            table=self.table,
        )
        self.assertEqual(resp_bad_id["statusCode"], 400)

        # Invalid product price <= 0 and stock < 0
        for bad_prod in (
            {"category_id": "CAT01", "product_name": "Zero", "price": "0", "stock_quantity": 5},
            {"category_id": "CAT01", "product_name": "Neg", "price": "-100", "stock_quantity": 5},
            {"category_id": "CAT01", "product_name": "BadStock", "price": "1000", "stock_quantity": -1},
        ):
            resp_prod = product_handler(
                {"requestContext": {"http": {"method": "POST"}}, "rawPath": "/products", "body": json.dumps(bad_prod)},
                table=self.table,
            )
            self.assertEqual(resp_prod["statusCode"], 400)

        # Invalid order quantity <= 0, invalid status, and invalid date range
        resp_qty = order_handler(
            {
                "requestContext": {"http": {"method": "POST"}},
                "rawPath": "/orders",
                "body": json.dumps({"customer_id": "C0001", "items": [{"product_id": "P0001", "quantity": 0}]}),
            },
            table=self.table,
            client=self.client,
        )
        self.assertEqual(resp_qty["statusCode"], 400)

        resp_status = order_handler(
            {
                "requestContext": {"http": {"method": "GET"}},
                "rawPath": "/orders",
                "queryStringParameters": {"status": "INVALID_STATUS"},
            },
            table=self.table,
            client=self.client,
        )
        self.assertEqual(resp_status["statusCode"], 400)

        resp_bad_date = order_handler(
            {
                "requestContext": {"http": {"method": "GET"}},
                "rawPath": "/orders",
                "queryStringParameters": {
                    "status": "COMPLETED",
                    "start_date": "2026-13-45",
                    "end_date": "2026-10-31",
                },
            },
            table=self.table,
            client=self.client,
        )
        self.assertEqual(resp_bad_date["statusCode"], 400)

        # Malformed JSON body
        resp_json = product_handler(
            {"requestContext": {"http": {"method": "POST"}}, "rawPath": "/products", "body": "{bad json"},
            table=self.table,
        )
        self.assertEqual(resp_json["statusCode"], 400)

    def test_not_found_and_internal_error_no_stack_trace(self) -> None:
        resp_404 = customer_handler(
            {"requestContext": {"http": {"method": "GET"}}, "rawPath": "/customers/C9999", "pathParameters": {"customer_id": "C9999"}},
            table=self.table,
        )
        self.assertEqual(resp_404["statusCode"], 404)

        class _BrokenTable:
            def get_item(self, **_kwargs: Any) -> None:
                raise RuntimeError("sensitive internal traceback detail")

        resp_500 = product_handler(
            {"requestContext": {"http": {"method": "GET"}}, "rawPath": "/products/P0001", "pathParameters": {"product_id": "P0001"}},
            table=_BrokenTable(),
        )
        self.assertEqual(resp_500["statusCode"], 500)
        self.assertNotIn("sensitive internal traceback detail", resp_500["body"])
        self.assertNotIn("Traceback", resp_500["body"])
        self.assertEqual(json.loads(resp_500["body"])["error"]["message"], "Internal server error.")

    def test_structured_json_logging(self) -> None:
        import io
        import logging

        api_logger = logging.getLogger("ecommerce.api")
        buf = io.StringIO()
        handler = logging.StreamHandler(buf)
        api_logger.addHandler(handler)
        try:
            ctx = types.SimpleNamespace(aws_request_id="req-test-123")
            resp = customer_handler(
                {
                    "requestContext": {"http": {"method": "GET"}},
                    "rawPath": "/customers/C0001",
                    "pathParameters": {"customer_id": "C0001"},
                },
                context=ctx,
                table=self.table,
            )
            self.assertEqual(resp["statusCode"], 200)
        finally:
            api_logger.removeHandler(handler)

        log_lines = [line for line in buf.getvalue().splitlines() if line.strip()]
        self.assertEqual(len(log_lines), 1)
        log_record = json.loads(log_lines[0])
        self.assertEqual(log_record["service"], "ecommerce-customer-api")
        self.assertEqual(log_record["request_id"], "req-test-123")
        self.assertEqual(log_record["method"], "GET")
        self.assertEqual(log_record["status_code"], 200)
        self.assertIn("duration_ms", log_record)
        self.assertNotIn("customer0001@example.com", log_lines[0])


if __name__ == "__main__":
    unittest.main()
