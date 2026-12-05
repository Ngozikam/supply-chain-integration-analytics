CREATE TABLE inventory (
    inventory_id INTEGER PRIMARY KEY,
    warehouse TEXT NOT NULL,
    sku TEXT NOT NULL,
    on_hand INTEGER NOT NULL CHECK (on_hand >= 0),
    reorder_point INTEGER NOT NULL CHECK (reorder_point >= 0),
    UNIQUE (warehouse, sku)
);