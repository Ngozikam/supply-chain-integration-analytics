import sqlite3
import unittest
from pathlib import Path

SCHEMA = Path(__file__).resolve().parents[1] / "schema.sql"


class PurchaseOrderTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript(SCHEMA.read_text(encoding="utf-8"))
        self.db.execute(
            """
            INSERT INTO inventory (warehouse, sku, on_hand, reorder_point)
            VALUES (?, ?, ?, ?)
            """,
            ("Dallas", "FIBER-GATEWAY", 18, 25),
        )

    def insert_order(self, warehouse):
        self.db.execute(
            """
            INSERT INTO purchase_orders
                (id, supplier, warehouse, sku, ordered, promised)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            ("PO-101", "Demo Fiber Supplier", warehouse, "FIBER-GATEWAY", 40, "2027-06-12"),
        )

    def test_order_for_known_warehouse_and_sku_is_accepted(self):
        self.insert_order("Dallas")
        row = self.db.execute(
            "SELECT ordered FROM purchase_orders WHERE id = ?", ("PO-101",)
        ).fetchone()
        self.assertEqual(row, (40,))

    def test_order_for_unknown_warehouse_and_sku_is_rejected(self):
        with self.assertRaisesRegex(sqlite3.IntegrityError, "FOREIGN KEY constraint failed"):
            self.insert_order("Houston")