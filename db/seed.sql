-- Sample data. Run after schema.sql

INSERT INTO plan (name, fee, classes_per_month) VALUES
    ('Basic', 9.99, 10),
    ('Premium', 24.99, 30);

INSERT INTO staff (email, name, password, phone, hire_date) VALUES
    ('admin@email.com', 'Admin', 'Password1', '320-123-4567', '2026-01-01');

INSERT INTO trainer (email, name, password, phone, specialty, hire_date) VALUES
    ('tyler_anderson@email.com', 'Tyler Anderson', 'Password1', '480-628-8932', 'Cycling', '2025-05-11'),
    ('alyssa_ryan@email.com', 'Alyssa Ryan', 'Password2', '480-068-7764', 'Yoga', '2026-09-09'),
    ('alec_goldschmidt@email.com', 'Alec Goldschmidt', 'Password3', '480-194-8885', 'Weightlifting', '2026-11-01');

INSERT INTO member (email, name, password, phone, date_of_birth, plan_name, membership_start_date, membership_status) VALUES
    ('smountee@asu.edu', 'Stockton Mounteer', 'Password1', '480-123-4567', '2000-01-01', 'Basic', '2026-11-01', 'Active'),
    ('araman31@asu.edu', 'Atul Raman', 'Password2', '123-456-7890', '2001-02-02', 'Premium', '2026-11-03', 'Active'),
    ('kmmcdo13@asu.edu', 'Kaleb Mcdonald', 'Password3', '601-123-4567', '2002-03-03', 'Premium', '2026-10-15', 'Active'),
    ('gjgino@asu.edu', 'George Gino', 'Password4', '408-123-4567', '2003-04-04', 'Basic', '2026-10-01', 'Cancelled');

INSERT INTO fitness_class (class_id, name, description, start_time, duration_minutes, capacity, trainer_email) VALUES
    (1, 'Introduction to Weightlifting', 'This class is a beginners guide to weightlifting', '2026-11-01 07:30:00', 60, 15, 'alec_goldschmidt@email.com'),
    (2, 'Evening Yoga', 'An evening yoga class to end your day', '2026-11-02 18:00:00', 60, 25, 'alyssa_ryan@email.com'),
    (3, 'Endurance Cycling', 'A cycling class with a focus on endurance riding', '2026-11-04 18:00:00', 60, 30, 'tyler_anderson@email.com'),
    (4, 'Evening Yoga', 'An evening yoga class to end your day', '2026-11-09 18:00:00', 60, 25, 'alyssa_ryan@email.com');

INSERT INTO registration (member_email, class_id, status, registration_date) VALUES
    ('smountee@asu.edu', 3, 'Registered', '2026-11-03'),
    ('araman31@asu.edu', 3, 'Registered', '2026-11-02'),
    ('smountee@asu.edu', 4, 'Cancelled', '2026-11-04'),
    ('kmmcdo13@asu.edu', 1, 'Registered', '2026-10-31'),
    ('gjgino@asu.edu', 1, 'Registered', '2026-10-29');
