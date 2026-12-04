-- =====================================================================
--  Sports Club Database — seed.sql
--  Тестовые данные: 50 строк суммарно.
--  Даты считаются от текущего дня (date('now')), поэтому активные
--  абонементы и ближайшие занятия остаются актуальными в любой день.
--  Запускать после schema.sql.
-- =====================================================================

PRAGMA foreign_keys = ON;

DELETE FROM payments;
DELETE FROM visits;
DELETE FROM class_bookings;
DELETE FROM classes;
DELETE FROM rooms;
DELETE FROM trainers;
DELETE FROM memberships;
DELETE FROM members;

-- ----------------------------- Участники (7) ------------------------
INSERT INTO members (id, full_name, email, phone, birth_date, joined_at, status) VALUES
    (1, 'Анна Смирнова',     'anna.smirnova@example.com', '+7 (900) 100-01-01', '1995-04-12', date('now', '-400 days'), 'active'),
    (2, 'Дмитрий Ковалёв',   'd.kovalev@example.com',     '+7 (900) 100-01-02', '1988-11-03', date('now', '-350 days'), 'active'),
    (3, 'Мария Петрова',     'maria.petrova@example.com', '+7 (900) 100-01-03', '2001-06-25', date('now', '-120 days'), 'active'),
    (4, 'Игорь Савельев',    'igor.savelyev@example.com', '+7 (900) 100-01-04', '1979-02-17', date('now', '-500 days'), 'active'),
    (5, 'Екатерина Волкова', 'e.volkova@example.com',     '+7 (900) 100-01-05', '2005-09-08', date('now', '-200 days'), 'frozen'),
    (6, 'Сергей Лебедев',    's.lebedev@example.com',     '+7 (900) 100-01-06', '1992-12-30', date('now', '-90 days'),  'active'),
    (7, 'Павел Никитин',     'p.nikitin@example.com',     '+7 (900) 100-01-07', '1985-07-21', date('now', '-365 days'), 'left');

-- ------------------------------ Тренеры (3) -------------------------
INSERT INTO trainers (id, full_name, email, specialization, hired_at) VALUES
    (1, 'Михаил Орлов',   'orlov@club.example',  'Силовые тренировки', date('now', '-800 days')),
    (2, 'Ирина Белова',   'belova@club.example', 'Йога и пилатес',     date('now', '-600 days')),
    (3, 'Алексей Громов', 'gromov@club.example', 'Бокс и плавание',    date('now', '-300 days'));

-- ------------------------------- Залы (4) ---------------------------
INSERT INTO rooms (id, name, capacity) VALUES
    (1, 'Зал «Лотос»', 14),
    (2, 'Зал «Сила»',  12),
    (3, 'Ринг',         8),
    (4, 'Бассейн',     16);

-- ------------------- Занятия: дата, тренер, зал (8) -----------------
INSERT INTO classes (id, title, trainer_id, room_id, starts_at, ends_at, capacity, price) VALUES
    (1, 'Йога',      2, 1, datetime('now', '-45 days', 'start of day', '+18 hours'), datetime('now', '-45 days', 'start of day', '+19 hours'), 14, 600.00),
    (2, 'Кроссфит',  1, 2, datetime('now', '-45 days', 'start of day', '+18 hours', '+30 minutes'), datetime('now', '-45 days', 'start of day', '+19 hours', '+30 minutes'), 12, 800.00),
    (3, 'Йога',      2, 1, datetime('now', '-40 days', 'start of day', '+18 hours'), datetime('now', '-40 days', 'start of day', '+19 hours'), 14, 600.00),
    (4, 'Пилатес',   2, 1, datetime('now', '-35 days', 'start of day', '+10 hours'), datetime('now', '-35 days', 'start of day', '+10 hours', '+50 minutes'), 10, 700.00),
    (5, 'Кроссфит',  1, 2, datetime('now', '-20 days', 'start of day', '+19 hours'), datetime('now', '-20 days', 'start of day', '+20 hours'), 12, 800.00),
    (6, 'Бокс',      3, 3, datetime('now', '-12 days', 'start of day', '+20 hours'), datetime('now', '-12 days', 'start of day', '+21 hours'), 8, 900.00),
    (7, 'Плавание',  3, 4, datetime('now', '-3 days',  'start of day', '+9 hours'),  datetime('now', '-3 days',  'start of day', '+9 hours', '+45 minutes'), 16, 750.00),
    (8, 'Йога',      2, 1, datetime('now', '+2 days',  'start of day', '+18 hours'), datetime('now', '+2 days',  'start of day', '+19 hours'), 14, 600.00);

-- ---------------------- Записи на занятия (9) -----------------------
-- Игорь записан на два пересекающихся занятия (Йога и Кроссфит).
INSERT INTO class_bookings (id, member_id, class_id, status, created_at) VALUES
    (1, 1, 1, 'attended', datetime('now', '-46 days')),
    (2, 4, 1, 'attended', datetime('now', '-46 days')),
    (3, 2, 2, 'attended', datetime('now', '-46 days')),
    (4, 4, 2, 'attended', datetime('now', '-46 days')),
    (5, 3, 3, 'attended', datetime('now', '-41 days')),
    (6, 5, 4, 'attended', datetime('now', '-36 days')),
    (7, 6, 5, 'attended', datetime('now', '-21 days')),
    (8, 5, 6, 'attended', datetime('now', '-13 days')),
    (9, 1, 8, 'booked',   datetime('now', '-1 days'));

-- ------------------- Фактические визиты в клуб (6) ------------------
INSERT INTO visits (id, member_id, visited_at, note) VALUES
    (1, 1, datetime('now', '-40 days'), 'Самостоятельная тренировка'),
    (2, 2, datetime('now', '-20 days'), 'Кроссфит'),
    (3, 3, datetime('now', '-4 days'),  'Пилатес'),
    (4, 4, datetime('now', '-45 days'), 'Йога'),
    (5, 5, datetime('now', '-13 days'), 'Бокс'),
    (6, 6, datetime('now', '-3 days'),  'Плавание');

-- ------------------------- Абонементы (7) ---------------------------
-- У Марии (membership_id = 3) оплаты нет — абонемент оформлен в долг.
INSERT INTO memberships (id, member_id, type, price, start_date, end_date) VALUES
    (1, 1, 'Годовой',     24000.00, date('now', '-300 days'), date('now', '+65 days')),
    (2, 2, 'Квартальный',  9000.00, date('now', '-80 days'),  date('now', '+10 days')),
    (3, 3, 'Месячный',     3500.00, date('now', '-2 days'),   date('now', '+28 days')),
    (4, 4, 'Годовой',     24000.00, date('now', '-350 days'), date('now', '+15 days')),
    (5, 5, 'Месячный',     3500.00, date('now', '-45 days'),  date('now', '-15 days')),
    (6, 6, 'Квартальный',  9000.00, date('now', '-30 days'),  date('now', '+60 days')),
    (7, 7, 'Месячный',     3500.00, date('now', '-60 days'),  date('now', '-30 days'));

-- ---------------------------- Оплаты (6) ----------------------------
INSERT INTO payments (id, member_id, membership_id, amount, paid_at, method, note) VALUES
    (1, 1, 1, 24000.00, date('now', '-300 days'), 'card',     'Годовой абонемент'),
    (2, 2, 2,  9000.00, date('now', '-80 days'),  'card',     'Квартальный абонемент'),
    (3, 4, 4, 24000.00, date('now', '-350 days'), 'transfer', 'Годовой абонемент'),
    (4, 5, 5,  3500.00, date('now', '-45 days'),  'cash',     'Месячный абонемент'),
    (5, 6, 6,  9000.00, date('now', '-30 days'),  'card',     'Квартальный абонемент'),
    (6, 7, 7,  3500.00, date('now', '-60 days'),  'cash',     'Месячный абонемент');
