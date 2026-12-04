-- Craft Living: update product image URLs for an already-seeded database.
-- Run this file in Supabase SQL Editor. It changes only image_url; no rows are inserted.

UPDATE products AS p
SET image_url = v.image_url
FROM (VALUES
    ('Amara Dining Table', 'https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1200&q=85'),
    ('Merrow Office Desk', 'https://images.unsplash.com/photo-1497366754035-f200968a6e72?auto=format&fit=crop&w=1200&q=85'),
    ('Solstice Bed Frame (Queen)', 'https://images.unsplash.com/photo-1505693416388-ac5ce068fe85?auto=format&fit=crop&w=1200&q=85'),
    ('Haldane Wardrobe 3-Door', 'https://images.unsplash.com/photo-1595428774223-ef52624120d2?auto=format&fit=crop&w=1200&q=85'),
    ('Elmcroft Bookshelf', 'https://images.unsplash.com/photo-1594620302200-9a762244a156?auto=format&fit=crop&w=1200&q=85'),
    ('Tulane 3-Seater Sofa', 'https://images.unsplash.com/photo-1555041469-a586c61ea9bc?auto=format&fit=crop&w=1200&q=85'),
    ('Birchwood Coffee Table', 'https://images.unsplash.com/photo-1538688423619-a81d3f23454b?auto=format&fit=crop&w=1200&q=85'),
    ('Lindmark TV Stand', 'https://images.unsplash.com/photo-1593359677879-a4bb92f829d1?auto=format&fit=crop&w=1200&q=85'),
    ('Amara Dining Chair (Set of 2)', 'https://images.unsplash.com/photo-1503602642458-232111445657?auto=format&fit=crop&w=1200&q=85'),
    ('Marlow Three-Seater', 'https://images.unsplash.com/photo-1540574163026-643ea20ade25?auto=format&fit=crop&w=1200&q=85')
) AS v(name, image_url)
WHERE p.name = v.name;
