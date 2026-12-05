PRAGMA foreign_keys = ON;

CREATE TABLE inventory (
    inventory_id INTEGER PRIMARY KEY,
    warehouse TEXT NOT NULL,
    sku TEXT NOT NULL,
    on_hand INTEGER NOT NULL CHECK (on_hand >= 0),
    reorder_point INTEGER NOT NULL CHECK (reorder_point >= 0),
    UNIQUE (warehouse, sku)
);

CREATE TABLE purchase_orders (
    id TEXT PRIMARY KEY NOT NULL,
    supplier TEXT NOT NULL,
    warehouse TEXT NOT NULL,
    sku TEXT NOT NULL,
    ordered INTEGER NOT NULL CHECK (ordered > 0),
    promised TEXT NOT NULL,
    FOREIGN KEY (warehouse, sku) REFERENCES inventory (warehouse, sku)
);