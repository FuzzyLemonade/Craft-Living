-- =====================================================================
-- superadmin_access.sql  -  gives the Superadmin their OWN database login
-- (so nobody has to share the owner's main "postgres" password)
--
-- WHO RUNS IT:  the project OWNER, in Supabase -> SQL Editor.
-- BEFORE YOU RUN IT:  replace CHANGE_ME_STRONG_PASSWORD below, inside the SQL Editor
--   window only. Use letters and numbers (no quote marks). NEVER save the real
--   password in this file and NEVER commit it to GitHub. Send it to the Superadmin privately.
--
-- WHAT THE LOGIN CAN DO:    read + write the data in our tables (so the website runs for them),
--                           read the 3 export views.
-- WHAT IT CANNOT DO:        change or delete tables/views, or touch any other Supabase setting.
--
-- The Superadmin connects with:  user  superadmin_dev.YOUR-PROJECT-ID  + this password
-- (host / port: Supabase -> Connect -> Session pooler, port 5432).
-- Change the password later:  ALTER ROLE superadmin_dev WITH PASSWORD 'new-password';
-- =====================================================================

CREATE ROLE superadmin_dev WITH LOGIN PASSWORD 'CHANGE_ME_STRONG_PASSWORD';

GRANT USAGE ON SCHEMA public TO superadmin_dev;
GRANT SELECT, INSERT, UPDATE, DELETE
    ON customers, admins, products, materials, orders, order_items TO superadmin_dev;
GRANT SELECT ON export_customer, export_inventory, export_sales TO superadmin_dev;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO superadmin_dev;      -- needed to add new rows
GRANT EXECUTE ON FUNCTION manila_now(), set_updated_at() TO superadmin_dev;

-- Our tables have Row Level Security ON (see schema.sql), which blocks every login that is not
-- the owner. These policies say "superadmin_dev is allowed". Nobody else gets in.
DROP POLICY IF EXISTS superadmin_dev_all ON customers;
DROP POLICY IF EXISTS superadmin_dev_all ON admins;
DROP POLICY IF EXISTS superadmin_dev_all ON products;
DROP POLICY IF EXISTS superadmin_dev_all ON materials;
DROP POLICY IF EXISTS superadmin_dev_all ON orders;
DROP POLICY IF EXISTS superadmin_dev_all ON order_items;
CREATE POLICY superadmin_dev_all ON customers   FOR ALL TO superadmin_dev USING (true) WITH CHECK (true);
CREATE POLICY superadmin_dev_all ON admins      FOR ALL TO superadmin_dev USING (true) WITH CHECK (true);
CREATE POLICY superadmin_dev_all ON products    FOR ALL TO superadmin_dev USING (true) WITH CHECK (true);
CREATE POLICY superadmin_dev_all ON materials   FOR ALL TO superadmin_dev USING (true) WITH CHECK (true);
CREATE POLICY superadmin_dev_all ON orders      FOR ALL TO superadmin_dev USING (true) WITH CHECK (true);
CREATE POLICY superadmin_dev_all ON order_items FOR ALL TO superadmin_dev USING (true) WITH CHECK (true);

-- ---------------------------------------------------------------------
-- TO REMOVE THE SUPERADMIN'S ACCESS LATER, run these two lines:
--   DROP OWNED BY superadmin_dev;
--   DROP ROLE superadmin_dev;
-- ---------------------------------------------------------------------
