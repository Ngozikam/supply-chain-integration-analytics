import sqlite3
import unittest
from pathlib import Path

SCHEMA = Path(__file__).resolve().parents[1] / "schema.sql"


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript(SCHEMA.read_text(encoding="utf-8"))

    def insert_inventory(self, warehouse, sku, on_hand, reorder_point):
        return self.db.execute(
            """
            INSERT INTO inventory (warehouse, sku, on_hand, reorder_point)
            VALUES (?, ?, ?, ?)
            """,
            (warehouse, sku, on_hand, reorder_point),
        )

    def test_valid_insert_assigns_inventory_id(self):
        self.insert_inventory("Dallas", "FIBER-GATEWAY", 18, 25)
        row = self.db.execute("SELECT * FROM inventory").fetchone()
        self.assertEqual(row, (1, "Dallas", "FIBER-GATEWAY", 18, 25))

    def test_same_sku_allowed_in_two_warehouses(self):
        self.insert_inventory("Dallas", "FIBER-GATEWAY", 18, 25)
        self.insert_inventory("Houston", "FIBER-GATEWAY", 70, 25)
        rows = self.db.execute(
            "SELECT warehouse, on_hand FROM inventory ORDER BY warehouse"
        ).fetchall()
        self.assertEqual(rows, [("Dallas", 18), ("Houston", 70)])

    def test_duplicate_warehouse_and_sku_rejected(self):
        self.insert_inventory("Dallas", "FIBER-GATEWAY", 18, 25)
        with self.assertRaisesRegex(sqlite3.IntegrityError, "UNIQUE constraint failed"):
            self.insert_inventory("Dallas", "FIBER-GATEWAY", 20, 25)
        rows = self.db.execute("SELECT on_hand FROM inventory").fetchall()
        self.assertEqual(rows, [(18,)])

    def test_negative_on_hand_rejected(self):
        with self.assertRaisesRegex(sqlite3.IntegrityError, "CHECK constraint failed"):
            self.insert_inventory("Dallas", "FIBER-JUMPER", -1, 20)
        count = self.db.execute("SELECT COUNT(*) FROM inventory").fetchone()[0]
        self.assertEqual(count, 0)