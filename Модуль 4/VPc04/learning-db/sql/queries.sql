-- VPc04. Запускайте целиком один раз в новой пустой базе SQLite.
PRAGMA foreign_keys = ON;

BEGIN;

CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    category TEXT,
    price REAL,
    sku TEXT UNIQUE
);

-- Три товара добавлены по одному.
INSERT INTO products (name, category, price, sku)
VALUES ('Уголок крепёжный', 'Коннекторы', 250, 'ABC-001');

INSERT INTO products (name, category, price, sku)
VALUES ('Опора стойки', 'Коннекторы', 480, 'ABC-002');

INSERT INTO products (name, category, price, sku)
VALUES ('Свая винтовая', 'Сваи', 2500, 'SV-001');

-- Создаём 98 учебных товаров средствами SQLite.
WITH RECURSIVE numbers(n) AS (
    SELECT 1
    UNION ALL
    SELECT n + 1 FROM numbers WHERE n < 98
)
INSERT INTO products (name, category, price, sku)
SELECT 'Учебный товар ' || n,
       CASE WHEN n <= 49 THEN 'Коннекторы' ELSE 'Сваи' END,
       200 + n * 30,
       printf('TEST-%03d', n)
FROM numbers;

-- Меняем цену одного товара, описание другого и цены учебных коннекторов.
UPDATE products
SET price = 500
WHERE sku = 'ABC-002';

UPDATE products
SET description = 'Учебный пример винтовой сваи'
WHERE sku = 'SV-001';

UPDATE products
SET price = ROUND(price * 0.90, 2)
WHERE category = 'Коннекторы' AND sku LIKE 'TEST-%';

-- Перед удалением проверяем, какую строку затронет условие.
SELECT name, sku
FROM products
WHERE sku = 'TEST-098';

DELETE FROM products
WHERE sku = 'TEST-098';

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    order_date TEXT NOT NULL
);

INSERT INTO orders (product_id, quantity, order_date)
VALUES (1, 4, '2026-12-05'),
       (2, 2, '2026-12-06'),
       (3, 6, '2026-12-07');

COMMIT;

-- Показываем товары в заказах и сумму по текущей цене каталога.
SELECT orders.id AS order_id,
       products.name AS product_name,
       orders.quantity,
       products.price * orders.quantity AS total
FROM orders
JOIN products ON orders.product_id = products.id
ORDER BY orders.id;

-- Сумма заказов по категориям.
SELECT products.category,
       SUM(products.price * orders.quantity) AS category_total
FROM orders
JOIN products ON orders.product_id = products.id
GROUP BY products.category
ORDER BY category_total DESC;

-- Количество товаров и средняя цена для категорий с более чем пятью товарами.
SELECT category,
       COUNT(*) AS product_count,
       ROUND(AVG(price), 2) AS average_price
FROM products
GROUP BY category
HAVING COUNT(*) > 5
ORDER BY category;

-- Артикулы, начинающиеся с ABC.
SELECT sku, name, price
FROM products
WHERE UPPER(sku) LIKE 'ABC%'
ORDER BY sku;

-- Три самых дорогих товара из категории «Сваи».
SELECT sku, name, price
FROM products
WHERE category = 'Сваи'
ORDER BY price DESC
LIMIT 3;

-- Итог после удаления: 100 товаров.
SELECT COUNT(*) AS product_count FROM products;
