-- =====================================================================
--  Sports Club Database — checks.sql
--  10 проверочных запросов к базе. Запускать после seed.sql.
--  Каждый запрос отделён комментарием с тем, что он показывает.
-- =====================================================================

-- ---------------------------------------------------------------------
-- 1. Кто сейчас имеет активный абонемент
-- ---------------------------------------------------------------------
SELECT m.full_name,
       ms.type,
       ms.start_date,
       ms.end_date,
       CAST(julianday(ms.end_date) - julianday(date('now')) AS INTEGER) AS days_left
FROM memberships ms
JOIN members m ON m.id = ms.member_id
WHERE date('now') BETWEEN ms.start_date AND ms.end_date
ORDER BY ms.end_date;

-- ---------------------------------------------------------------------
-- 2. Сколько людей записано на занятия (по датам и направлениям)
-- ---------------------------------------------------------------------
SELECT date(c.starts_at)  AS class_date,
       time(c.starts_at)  AS starts_at,
       c.title            AS class_title,
       t.full_name        AS trainer,
       r.name             AS room,
       COUNT(b.id)        AS people_signed_up
FROM classes c
JOIN trainers t            ON t.id = c.trainer_id
JOIN rooms r               ON r.id = c.room_id
LEFT JOIN class_bookings b ON b.class_id = c.id
                          AND b.status IN ('booked', 'attended')
GROUP BY c.id
ORDER BY c.starts_at;

-- ---------------------------------------------------------------------
-- 3. Список тренеров и какие занятия они ведут
-- ---------------------------------------------------------------------
SELECT t.full_name        AS trainer,
       t.specialization,
       c.title            AS class_title,
       c.starts_at,
       r.name             AS room
FROM trainers t
LEFT JOIN classes c ON c.trainer_id = t.id
LEFT JOIN rooms r   ON r.id = c.room_id
ORDER BY t.full_name, c.starts_at;

-- ---------------------------------------------------------------------
-- 4. Участники, которые давно не посещали клуб (30+ дней или ни разу)
-- ---------------------------------------------------------------------
SELECT m.full_name,
       m.email,
       MAX(date(v.visited_at)) AS last_visit
FROM members m
LEFT JOIN visits v ON v.member_id = m.id
GROUP BY m.id
HAVING last_visit IS NULL
    OR last_visit < date('now', '-30 days')
ORDER BY last_visit;

-- ---------------------------------------------------------------------
-- 5. Топ-3 самых популярных занятий (по фактическим посещениям)
-- ---------------------------------------------------------------------
SELECT c.title,
       COUNT(b.id) AS visits_count
FROM classes c
JOIN class_bookings b ON b.class_id = c.id AND b.status = 'attended'
GROUP BY c.title
ORDER BY visits_count DESC, c.title
LIMIT 3;

-- ---------------------------------------------------------------------
-- 6. Сколько клуб заработал по видам абонементов
-- ---------------------------------------------------------------------
SELECT ms.type                  AS membership_type,
       COUNT(p.id)              AS payments_count,
       COALESCE(SUM(p.amount), 0) AS revenue
FROM memberships ms
LEFT JOIN payments p ON p.membership_id = ms.id
GROUP BY ms.type
ORDER BY revenue DESC;

-- ---------------------------------------------------------------------
-- 7. Конфликты в расписании: у одного участника пересекаются занятия
-- ---------------------------------------------------------------------
SELECT m.full_name,
       c1.title     AS class_a,
       c1.starts_at AS a_from,
       c1.ends_at   AS a_to,
       c2.title     AS class_b,
       c2.starts_at AS b_from,
       c2.ends_at   AS b_to
FROM class_bookings b1
JOIN class_bookings b2 ON b2.member_id = b1.member_id
                      AND b2.id > b1.id
JOIN classes c1 ON c1.id = b1.class_id
JOIN classes c2 ON c2.id = b2.class_id
JOIN members m  ON m.id  = b1.member_id
WHERE b1.status IN ('booked', 'attended')
  AND b2.status IN ('booked', 'attended')
  AND c1.starts_at < c2.ends_at
  AND c2.starts_at < c1.ends_at
ORDER BY m.full_name, c1.starts_at;

-- ---------------------------------------------------------------------
-- 8. Ближайшие занятия и свободные места (запись vs вместимость)
-- ---------------------------------------------------------------------
SELECT c.title,
       c.starts_at,
       r.name                      AS room,
       c.capacity,
       COUNT(b.id)                 AS booked,
       c.capacity - COUNT(b.id)    AS free_seats
FROM classes c
JOIN rooms r               ON r.id = c.room_id
LEFT JOIN class_bookings b ON b.class_id = c.id
                          AND b.status IN ('booked', 'attended')
WHERE c.starts_at >= datetime('now')
GROUP BY c.id
ORDER BY c.starts_at;

-- ---------------------------------------------------------------------
-- 9. Активные абонементы без оплаты (должники)
-- ---------------------------------------------------------------------
SELECT m.full_name,
       ms.type       AS membership_type,
       ms.start_date,
       ms.end_date,
       ms.price      AS amount_due
FROM memberships ms
JOIN members m ON m.id = ms.member_id
WHERE date('now') BETWEEN ms.start_date AND ms.end_date
  AND NOT EXISTS (
        SELECT 1 FROM payments p WHERE p.membership_id = ms.id
      )
ORDER BY ms.end_date;

-- ---------------------------------------------------------------------
-- 10. Выручка по месяцам
-- ---------------------------------------------------------------------
SELECT strftime('%Y-%m', p.paid_at) AS month,
       COUNT(*)                     AS payments_count,
       SUM(p.amount)                AS revenue
FROM payments p
GROUP BY month
ORDER BY month;
