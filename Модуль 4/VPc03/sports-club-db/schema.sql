-- =====================================================================
--  Sports Club Database — schema.sql
--  СУБД: SQLite 3
--  Назначение: схема БД спортивного клуба.
--  8 таблиц: members, trainers, rooms, classes, class_bookings,
--            visits, memberships, payments.
--  Порядок запуска: schema.sql -> seed.sql -> checks.sql
-- =====================================================================

PRAGMA foreign_keys = ON;

-- Удаляем таблицы в обратном порядке зависимостей,
-- чтобы файл можно было запускать повторно.
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS visits;
DROP TABLE IF EXISTS class_bookings;
DROP TABLE IF EXISTS classes;
DROP TABLE IF EXISTS rooms;
DROP TABLE IF EXISTS trainers;
DROP TABLE IF EXISTS memberships;
DROP TABLE IF EXISTS members;

-- ---------------------------------------------------------------------
-- 1. Участники клуба
-- ---------------------------------------------------------------------
CREATE TABLE members (
    id         INTEGER PRIMARY KEY,
    full_name  TEXT    NOT NULL,
    email      TEXT    NOT NULL UNIQUE,
    phone      TEXT    NOT NULL UNIQUE,
    birth_date TEXT    NOT NULL
               -- CHECK: участнику не меньше 14 лет.
               -- date('now') нельзя использовать в CHECK (SQLite запрещает
               -- недетерминированные функции), поэтому граница зафиксирована
               -- как "не позже 2012-12-04" = 14 лет на дату сдачи работы.
               CHECK (birth_date >= '1930-01-01' AND birth_date <= '2012-12-04'),
    joined_at  TEXT    NOT NULL DEFAULT (date('now')),
    status     TEXT    NOT NULL DEFAULT 'active'
               CHECK (status IN ('active', 'frozen', 'left'))
);

-- ---------------------------------------------------------------------
-- 2. Тренеры
-- ---------------------------------------------------------------------
CREATE TABLE trainers (
    id             INTEGER PRIMARY KEY,
    full_name      TEXT NOT NULL,
    email          TEXT NOT NULL UNIQUE,
    specialization TEXT NOT NULL,
    hired_at       TEXT NOT NULL
);

-- ---------------------------------------------------------------------
-- 3. Залы
-- ---------------------------------------------------------------------
CREATE TABLE rooms (
    id       INTEGER PRIMARY KEY,
    name     TEXT    NOT NULL UNIQUE,
    capacity INTEGER NOT NULL CHECK (capacity > 0)
);

-- ---------------------------------------------------------------------
-- 4. Занятия
--    Одна строка = конкретное занятие: направление, тренер, зал,
--    дата и время начала/окончания.
-- ---------------------------------------------------------------------
CREATE TABLE classes (
    id         INTEGER PRIMARY KEY,
    title      TEXT    NOT NULL,
    trainer_id INTEGER NOT NULL
               REFERENCES trainers(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    room_id    INTEGER NOT NULL
               REFERENCES rooms(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    starts_at  TEXT    NOT NULL,          -- 'YYYY-MM-DD HH:MM:SS'
    ends_at    TEXT    NOT NULL,
    capacity   INTEGER NOT NULL CHECK (capacity > 0),   -- CHECK №2
    price      REAL    NOT NULL CHECK (price > 0),      -- CHECK №3
    CHECK (ends_at > starts_at),                        -- CHECK №4
    CHECK (time(starts_at) >= '07:00:00' AND time(ends_at) <= '23:00:00')
);

CREATE INDEX idx_classes_trainer    ON classes(trainer_id);
CREATE INDEX idx_classes_room       ON classes(room_id);
CREATE INDEX idx_classes_starts_at  ON classes(starts_at);

-- ---------------------------------------------------------------------
-- 5. Записи на занятия
--    status: booked — записан, attended — пришёл,
--            no_show — не пришёл, cancelled — отменил
-- ---------------------------------------------------------------------
CREATE TABLE class_bookings (
    id         INTEGER PRIMARY KEY,
    member_id  INTEGER NOT NULL
               REFERENCES members(id) ON DELETE CASCADE ON UPDATE CASCADE,
    class_id   INTEGER NOT NULL
               REFERENCES classes(id) ON DELETE CASCADE ON UPDATE CASCADE,
    status     TEXT    NOT NULL DEFAULT 'booked'
               CHECK (status IN ('booked', 'attended', 'no_show', 'cancelled')),
    created_at TEXT    NOT NULL DEFAULT (datetime('now')),
    UNIQUE (member_id, class_id)                        -- CHECK №5
);

CREATE INDEX idx_class_bookings_member ON class_bookings(member_id);
CREATE INDEX idx_class_bookings_class  ON class_bookings(class_id);

-- ---------------------------------------------------------------------
-- 6. Фактические визиты в клуб (проход на ресепшене)
--    Не привязаны к занятию: это сам факт посещения клуба.
-- ---------------------------------------------------------------------
CREATE TABLE visits (
    id         INTEGER PRIMARY KEY,
    member_id  INTEGER NOT NULL
               REFERENCES members(id) ON DELETE CASCADE ON UPDATE CASCADE,
    visited_at TEXT    NOT NULL,
    note       TEXT
);

CREATE INDEX idx_visits_member     ON visits(member_id);
CREATE INDEX idx_visits_visited_at ON visits(visited_at);

-- ---------------------------------------------------------------------
-- 7. Абонементы участников
-- ---------------------------------------------------------------------
CREATE TABLE memberships (
    id         INTEGER PRIMARY KEY,
    member_id  INTEGER NOT NULL
               REFERENCES members(id) ON DELETE CASCADE ON UPDATE CASCADE,
    type       TEXT    NOT NULL
               CHECK (type IN ('Месячный', 'Квартальный', 'Годовой', 'Студенческий')),
    price      REAL    NOT NULL CHECK (price > 0),     -- CHECK №6
    start_date TEXT    NOT NULL,
    end_date   TEXT    NOT NULL,
    CHECK (end_date > start_date)                       -- CHECK №7
);

CREATE INDEX idx_memberships_member ON memberships(member_id);

-- ---------------------------------------------------------------------
-- 8. Оплаты
--    membership_id может быть NULL — разовые оплаты (например, зал).
-- ---------------------------------------------------------------------
CREATE TABLE payments (
    id            INTEGER PRIMARY KEY,
    member_id     INTEGER NOT NULL
                  REFERENCES members(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    membership_id INTEGER
                  REFERENCES memberships(id) ON DELETE SET NULL ON UPDATE CASCADE,
    amount        REAL    NOT NULL CHECK (amount > 0),  -- CHECK №8
    paid_at       TEXT    NOT NULL,
    method        TEXT    NOT NULL CHECK (method IN ('card', 'cash', 'transfer')),
    note          TEXT
);

CREATE INDEX idx_payments_member  ON payments(member_id);
CREATE INDEX idx_payments_paid_at ON payments(paid_at);
