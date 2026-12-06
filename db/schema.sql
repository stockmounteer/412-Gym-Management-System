-- Run before seeding the mock data to create tables and relationships.
-- Dropping tables before creating new ones enables easy DB reset

DROP TABLE IF EXISTS registration CASCADE;
DROP TABLE IF EXISTS fitness_class CASCADE;
DROP TABLE IF EXISTS member CASCADE;
DROP TABLE IF EXISTS trainer CASCADE;
DROP TABLE IF EXISTS plan CASCADE;
DROP TABLE IF EXISTS staff CASCADE;

CREATE TABLE staff (
    email TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    password TEXT NOT NULL,
    phone TEXT,
    hire_date DATE NOT NULL
);

CREATE TABLE plan (
    name TEXT PRIMARY KEY,
    fee NUMERIC(4,2) NOT NULL CHECK (fee >= 0),
    classes_per_month INT NOT NULL CHECK (classes_per_month >= 1)
);

CREATE TABLE member (
    email TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    password TEXT NOT NULL,
    phone TEXT,
    date_of_birth DATE NOT NULL,
    plan_name TEXT NOT NULL REFERENCES plan (name),
    membership_start_date DATE NOT NULL,
    membership_status TEXT NOT NULL CHECK (membership_status IN ('Active', 'Canceled'))
);

CREATE TABLE trainer (
    email TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    password TEXT NOT NULL,
    phone TEXT,
    specialty TEXT,
    hire_date DATE NOT NULL
);

CREATE TABLE fitness_class (
    class_id INT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    start_time TIMESTAMP NOT NULL,
    duration_minutes INT NOT NULL CHECK (duration_minutes > 0),
    capacity INT NOT NULL CHECK (capacity > 0),
    trainer_email TEXT NOT NULL REFERENCES trainer (email)
);

CREATE TABLE registration (
    member_email TEXT REFERENCES member (email) ON DELETE CASCADE,
    class_id INT REFERENCES fitness_class (class_id) ON DELETE CASCADE,
    status TEXT NOT NULL CHECK (status IN ('Registered', 'Canceled')),
    registration_date DATE NOT NULL,
    PRIMARY KEY (member_email, class_id)
);
