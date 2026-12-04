-- =====================================================================
-- sample_data.sql  -  demo data so the pages are not empty
-- Run AFTER schema.sql:  Supabase -> SQL Editor -> New query -> paste this file -> Run
--
-- Demo logins:
--   admin     admin@craftliving.ph     /  admin123      (go to /admin)
--   customer  mariel@example.com       /  customer123
-- =====================================================================
INSERT INTO admins (admin_id, name, email, password_hash) VALUES
(1, 'Gian Bautista', 'admin@craftliving.ph', 'pbkdf2:sha256:1000000$czF2LK3BNTRV9lwq$17f19c243027bed29196a8f2e7ffec1c14905ce38c0f0d3977b2759f68a74f0b');

INSERT INTO customers (customer_id, customer_type, name, email, password_hash, phone, address, created_at) VALUES
(1, 'Individual', 'Mariel Santos',          'mariel@example.com',  'pbkdf2:sha256:1000000$iv9vtjymXgeCTQZp$9d56dc4535d711067e5257cc28c4a3401dd09b53f68e3632cd8b23b5cc12610e', '+63 917 555 0184', '128 Mabini Street, Quezon City',  manila_now() - INTERVAL '120 days'),
(2, 'Individual', 'Mara Villanueva',        'mara@example.com',    'pbkdf2:sha256:1000000$iv9vtjymXgeCTQZp$9d56dc4535d711067e5257cc28c4a3401dd09b53f68e3632cd8b23b5cc12610e', '+63 917 555 0218', '45 Rizal Avenue, Makati',       manila_now() - INTERVAL '35 days'),
(3, 'Corporate',  'Studio Norte Interiors', 'studionorte@example.com', 'pbkdf2:sha256:1000000$iv9vtjymXgeCTQZp$9d56dc4535d711067e5257cc28c4a3401dd09b53f68e3632cd8b23b5cc12610e', '+63 917 555 0217', '9 Bonifacio High Street, Taguig', manila_now() - INTERVAL '39 days'),
(4, 'Individual', 'Paolo Reyes',            'paolo@example.com',   'pbkdf2:sha256:1000000$iv9vtjymXgeCTQZp$9d56dc4535d711067e5257cc28c4a3401dd09b53f68e3632cd8b23b5cc12610e', '+63 917 555 0216', '77 Katipunan Road, Marikina',   manila_now() - INTERVAL '44 days');

-- name, category, description, price, sale_price, image_url, stock, reorder_level, is_new
INSERT INTO products (product_id, name, category, description, price, sale_price, image_url, stock, reorder_level, is_new) VALUES
(1,  'Amara Dining Table',            'Dining Tables', 'A compact four-seat dining table in natural oak.',                 18500, NULL,  'https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1200&q=85', 9,  3, 0),
(2,  'Merrow Office Desk',            'Office Desks',  'A practical desk with a cable channel and a wide work surface.',    9800,  8330,  'https://images.unsplash.com/photo-1497366754035-f200968a6e72?auto=format&fit=crop&w=1200&q=85', 12, 4, 0),
(3,  'Solstice Bed Frame (Queen)',    'Bed Frames',    'A queen bed frame with a simple headboard and strong slats.',       21500, NULL,  'https://images.unsplash.com/photo-1505693416388-ac5ce068fe85?auto=format&fit=crop&w=1200&q=85', 6,  3, 0),
(4,  'Haldane Wardrobe 3-Door',       'Wardrobes',     'A three-door wardrobe with generous hanging space.',                26900, NULL,  'https://images.unsplash.com/photo-1595428774223-ef52624120d2?auto=format&fit=crop&w=1200&q=85', 2,  3, 0),
(5,  'Elmcroft Bookshelf',            'Bookshelves',   'A tall four-shelf bookcase in solid wood.',                         7200,  6120,  'https://images.unsplash.com/photo-1594620302200-9a762244a156?auto=format&fit=crop&w=1200&q=85', 15, 5, 0),
(6,  'Tulane 3-Seater Sofa',          'Sofas',         'A generous three-seat sofa with deep cushions and natural fabric.', 32800, NULL,  'https://images.unsplash.com/photo-1555041469-a586c61ea9bc?auto=format&fit=crop&w=1200&q=85', 7,  3, 1),
(7,  'Birchwood Coffee Table',        'Coffee Tables', 'A light birch coffee table with a lower shelf.',                    6400,  NULL,  'https://images.unsplash.com/photo-1538688423619-a81d3f23454b?auto=format&fit=crop&w=1200&q=85', 10, 4, 1),
(8,  'Lindmark TV Stand',             'TV Stands',     'A low TV stand with open compartments and a closed cabinet.',       8100,  6885,  'https://images.unsplash.com/photo-1593359677879-a4bb92f829d1?auto=format&fit=crop&w=1200&q=85', 9,  3, 0),
(9,  'Amara Dining Chair (Set of 2)', 'Dining Chairs', 'A pair of upholstered dining chairs that match the Amara table.',    5600,  NULL,  'https://images.unsplash.com/photo-1503602642458-232111445657?auto=format&fit=crop&w=1200&q=85', 0,  6, 0),
(10, 'Marlow Three-Seater',           'Sofas',         'A deep three-seat sofa with removable linen covers.',               54800, NULL,  'https://images.unsplash.com/photo-1540574163026-643ea20ade25?auto=format&fit=crop&w=1200&q=85', 3,  5, 1);

-- name, unit, quantity, reorder_level
INSERT INTO materials (name, unit, quantity, reorder_level) VALUES
('Oak boards, kiln-dried', 'board ft', 86,  120),
('Marine plywood 18mm',    'sheet',    34,  15),
('High-density foam',      'kg',       95,  30),
('Aniline leather, tan',   'sq ft',    160, 60),
('Clear satin varnish',    'liter',    0,   10),
('Fasteners and screws',   'pack',     400, 100);

-- ---------- orders (dates are relative to "now" so the dashboard looks alive) ----------
INSERT INTO orders (order_id, customer_id, order_date, status, payment_method, payment_status, delivery_address, delivery_fee, total_amount) VALUES
(1, 1, manila_now() - INTERVAL '45 days', 'Delivered',          'GCash / Maya',     'Paid',   '128 Mabini Street, Quezon City',  850, 19350),
(2, 1, manila_now(),                            'Pending',            'Cash on Delivery', 'Unpaid', '128 Mabini Street, Quezon City',  850, 60480),
(3, 2, manila_now(),                            'Pending',            'Cash on Delivery', 'Unpaid', '45 Rizal Avenue, Makati',         850, 55650),
(4, 3, manila_now() - INTERVAL '1 days',  'Confirmed',          'Bank Transfer',    'Paid',   '9 Bonifacio High Street, Taguig', 850, 23250),
(5, 4, manila_now() - INTERVAL '4 days',  'Ready for Delivery', 'GCash / Maya',     'Paid',   '77 Katipunan Road, Marikina',     850, 40535),
(6, 3, manila_now() - INTERVAL '9 days',  'Delivered',          'Bank Transfer',    'Paid',   '9 Bonifacio High Street, Taguig', 850, 95630);

-- order_id, product_id, quantity, unit_price (price actually paid, sale price if it was on sale)
INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
(1, 1, 1, 18500),
(2, 6, 1, 32800), (2, 1, 1, 18500), (2, 2, 1, 8330),
(3, 10, 1, 54800),
(4, 9, 4, 5600),
(5, 6, 1, 32800), (5, 8, 1, 6885),
(6, 2, 6, 8330),  (6, 9, 8, 5600);

-- ---------- IMPORTANT (PostgreSQL only) ----------
-- The rows above were inserted with fixed ids (1, 2, 3 ...), so PostgreSQL's auto-number
-- counters are still at 1. Without this step the first NEW product/customer/order made on
-- the website would try to use id 1 again and fail with "duplicate key". These lines move
-- each counter past the highest id that already exists.
SELECT setval(pg_get_serial_sequence('admins',    'admin_id'),    (SELECT MAX(admin_id)    FROM admins));
SELECT setval(pg_get_serial_sequence('customers', 'customer_id'), (SELECT MAX(customer_id) FROM customers));
SELECT setval(pg_get_serial_sequence('products',  'product_id'),  (SELECT MAX(product_id)  FROM products));
SELECT setval(pg_get_serial_sequence('materials', 'material_id'), (SELECT MAX(material_id) FROM materials));
SELECT setval(pg_get_serial_sequence('orders',    'order_id'),    (SELECT MAX(order_id)    FROM orders));
SELECT setval(pg_get_serial_sequence('order_items','order_item_id'), (SELECT MAX(order_item_id) FROM order_items));
