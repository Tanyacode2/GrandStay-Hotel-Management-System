-- ==============================================================
-- HOTEL BOOKING MANAGEMENT SYSTEM - DATABASE SCHEMA
-- Target Database: MySQL 8.0+
-- File: schema.sql
-- ==============================================================

-- 1. Create the database if it doesn't already exist
CREATE DATABASE IF NOT EXISTS hotel_booking_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE hotel_booking_db;

-- ==============================================================
-- TABLE 1: ROOMS
-- Stores information about hotel room inventory, rates, and occupancy status.
-- ==============================================================
CREATE TABLE IF NOT EXISTS rooms (
    room_id INT AUTO_INCREMENT PRIMARY KEY,
    room_number VARCHAR(10) NOT NULL UNIQUE,
    room_type VARCHAR(50) NOT NULL,               -- 'Single', 'Double', 'Deluxe', 'Suite'
    price_per_night DECIMAL(10, 2) NOT NULL,
    capacity INT NOT NULL DEFAULT 1,
    status ENUM('Available', 'Occupied', 'Maintenance') NOT NULL DEFAULT 'Available',
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Constraints to prevent invalid data
    CONSTRAINT chk_room_price CHECK (price_per_night > 0.00),
    CONSTRAINT chk_room_capacity CHECK (capacity > 0),

    -- Indexes for fast filtering and searching
    INDEX idx_rooms_status (status),
    INDEX idx_rooms_type (room_type),
    INDEX idx_rooms_price (price_per_night)
) ENGINE=InnoDB;

-- ==============================================================
-- TABLE 2: GUESTS
-- Stores guest profile details, contact information, and ID proof.
-- ==============================================================
CREATE TABLE IF NOT EXISTS guests (
    guest_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(20) NOT NULL,
    id_proof_type VARCHAR(50),                   -- 'Aadhar Card', 'Passport', 'Driving License'
    id_proof_number VARCHAR(50),
    address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Indexes for searching guests by phone and email
    INDEX idx_guests_phone (phone),
    INDEX idx_guests_email (email),
    INDEX idx_guests_name (full_name)
) ENGINE=InnoDB;

-- ==============================================================
-- TABLE 3: BOOKINGS
-- Connects a guest to a room for a designated stay date range.
-- Enforces referential integrity to existing guests and rooms.
-- ==============================================================
CREATE TABLE IF NOT EXISTS bookings (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,
    booking_reference VARCHAR(20) NOT NULL UNIQUE, -- e.g., 'BK-2026-001'
    room_id INT NOT NULL,
    guest_id INT NOT NULL,
    check_in_date DATE NOT NULL,
    check_out_date DATE NOT NULL,
    total_nights INT NOT NULL,
    room_charge DECIMAL(10, 2) NOT NULL,
    booking_status ENUM('Booked', 'Active', 'Completed', 'Cancelled') NOT NULL DEFAULT 'Booked',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Foreign Key constraints (Protect active records)
    CONSTRAINT fk_booking_room 
        FOREIGN KEY (room_id) REFERENCES rooms(room_id) 
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_booking_guest 
        FOREIGN KEY (guest_id) REFERENCES guests(guest_id) 
        ON DELETE RESTRICT ON UPDATE CASCADE,

    -- Constraints: Check-out must be after check-in, valid nights and charges
    CONSTRAINT chk_booking_dates CHECK (check_out_date > check_in_date),
    CONSTRAINT chk_booking_nights CHECK (total_nights > 0),
    CONSTRAINT chk_booking_charge CHECK (room_charge >= 0.00),

    -- Indexes for checking overlapping bookings and listing stays
    INDEX idx_bookings_overlap (room_id, check_in_date, check_out_date, booking_status),
    INDEX idx_bookings_status (booking_status),
    INDEX idx_bookings_guest (guest_id)
) ENGINE=InnoDB;

-- ==============================================================
-- TABLE 4: PAYMENTS
-- Stores payment transactions, tax breakdown, and invoices upon checkout.
-- ==============================================================
CREATE TABLE IF NOT EXISTS payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL UNIQUE,                -- 1-to-1 relationship with booking
    invoice_number VARCHAR(20) NOT NULL UNIQUE,   -- e.g., 'INV-2026-001'
    base_amount DECIMAL(10, 2) NOT NULL,
    tax_amount DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    total_amount DECIMAL(10, 2) NOT NULL,
    payment_method ENUM('Cash', 'Credit Card', 'Debit Card', 'UPI', 'Net Banking') NOT NULL,
    payment_status ENUM('Pending', 'Paid', 'Refunded') NOT NULL DEFAULT 'Paid',
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Foreign Key: Linked directly to an existing booking
    CONSTRAINT fk_payment_booking 
        FOREIGN KEY (booking_id) REFERENCES bookings(booking_id) 
        ON DELETE CASCADE ON UPDATE CASCADE,

    -- Constraints to prevent negative monetary amounts
    CONSTRAINT chk_payment_base CHECK (base_amount >= 0.00),
    CONSTRAINT chk_payment_tax CHECK (tax_amount >= 0.00),
    CONSTRAINT chk_payment_total CHECK (total_amount >= 0.00),

    -- Indexes for financial queries and date filtering
    INDEX idx_payments_status (payment_status),
    INDEX idx_payments_date (payment_date)
) ENGINE=InnoDB;

-- ==============================================================
-- SAMPLE INITIAL DATA FOR TESTING AND EVALUATION
-- ==============================================================

-- 1. Insert Sample Rooms
INSERT INTO rooms (room_id, room_number, room_type, price_per_night, capacity, status, description) VALUES
(1, '101', 'Single', 1500.00, 1, 'Occupied', 'Cozy single room with single bed, work desk, and high-speed Wi-Fi'),
(2, '102', 'Double', 2500.00, 2, 'Available', 'Spacious double room with queen bed, smart TV, and city view'),
(3, '201', 'Deluxe', 3800.00, 2, 'Available', 'Deluxe AC room with king bed, minibar, and complimentary breakfast'),
(4, '202', 'Deluxe', 4000.00, 3, 'Available', 'Premium Deluxe room with extra sofa bed and private balcony'),
(5, '301', 'Suite', 6500.00, 4, 'Available', 'Luxury presidential suite with separate living area and jacuzzi')
ON DUPLICATE KEY UPDATE room_number=VALUES(room_number);

-- 2. Insert Sample Guests
INSERT INTO guests (guest_id, full_name, email, phone, id_proof_type, id_proof_number, address) VALUES
(1, 'Rahul Sharma', 'rahul.sharma@example.com', '9876543210', 'Aadhar Card', '1234-5678-9012', 'New Delhi, India'),
(2, 'Priya Patel', 'priya.patel@example.com', '9812345678', 'Passport', 'Z9876543', 'Mumbai, Maharashtra, India'),
(3, 'Amit Verma', 'amit.verma@example.com', '9123456780', 'Driving License', 'DL-0420110012345', 'Bangalore, Karnataka, India')
ON DUPLICATE KEY UPDATE full_name=VALUES(full_name);

-- 3. Insert Sample Bookings
-- Booking 1: Past completed booking
INSERT INTO bookings (booking_id, booking_reference, room_id, guest_id, check_in_date, check_out_date, total_nights, room_charge, booking_status) VALUES
(1, 'BK-2026-001', 2, 1, '2026-11-01', '2026-11-04', 3, 7500.00, 'Completed'),
-- Booking 2: Currently active booking (Rahul Sharma in Room 101)
(2, 'BK-2026-002', 1, 2, '2026-11-10', '2026-11-15', 5, 7500.00, 'Active'),
-- Booking 3: Upcoming reservation
(3, 'BK-2026-003', 3, 3, '2026-11-20', '2026-11-23', 3, 11400.00, 'Booked')
ON DUPLICATE KEY UPDATE booking_reference=VALUES(booking_reference);

-- 4. Insert Sample Payments
-- Payment for completed Booking 1
INSERT INTO payments (payment_id, booking_id, invoice_number, base_amount, tax_amount, total_amount, payment_method, payment_status, payment_date) VALUES
(1, 1, 'INV-2026-001', 7500.00, 900.00, 8400.00, 'Credit Card', 'Paid', '2026-11-04 11:30:00')
ON DUPLICATE KEY UPDATE invoice_number=VALUES(invoice_number);
