CREATE SCHEMA IF NOT EXISTS main.mcp_poc;


CREATE OR REPLACE TABLE main.mcp_poc.dc_inventory
USING DELTA AS

SELECT
    region,
    dc_id,
    sku_id,
    on_hand_qty,
    reorder_point,
    daily_demand

FROM VALUES
    ('APAC', 'DC-17', 'SKU-1001', 40, 100, 30),
    ('APAC', 'DC-09', 'SKU-2002', 75, 120, 20),
    ('APAC', 'DC-21', 'SKU-3003', 240, 180, 40),
    ('EMEA', 'DC-03', 'SKU-4004', 12, 90, 25),
    ('NAM',  'DC-11', 'SKU-5005', 320, 200, 35)

AS t(
    region,
    dc_id,
    sku_id,
    on_hand_qty,
    reorder_point,
    daily_demand
);