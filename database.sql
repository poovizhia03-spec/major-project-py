-- ================================================================
-- MediCare Pharmacy Management System - MySQL Database Script
-- ================================================================
-- Run this file in MySQL Workbench / CLI before starting the app:
--     mysql -u root -p < database.sql
-- ================================================================


create database medicare_pharmacy;
USE medicare_pharmacy;

-- ----------------------------------------------------------------
-- Table: users  (Login)
-- ----------------------------------------------------------------

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) DEFAULT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'admin',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ----------------------------------------------------------------
-- Table: medicines  (Medicine / Stock Management)
-- ----------------------------------------------------------------

CREATE TABLE medicines (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    category VARCHAR(80) DEFAULT NULL,
    manufacturer VARCHAR(120) DEFAULT NULL,
    batch_no VARCHAR(50) DEFAULT NULL,
    quantity INT NOT NULL DEFAULT 0,
    unit_price DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    reorder_level INT NOT NULL DEFAULT 10,
    expiry_date DATE DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ----------------------------------------------------------------
-- Table: sales  (Billing header / Sales History)
-- ----------------------------------------------------------------

CREATE TABLE sales (
    id INT AUTO_INCREMENT PRIMARY KEY,
    invoice_no VARCHAR(50) NOT NULL UNIQUE,
    customer_name VARCHAR(120) DEFAULT 'Walk-in Customer',
    customer_phone VARCHAR(20) DEFAULT NULL,
    total_amount DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    sale_date DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ----------------------------------------------------------------
-- Table: sale_items  (Billing line items)
-- ----------------------------------------------------------------

CREATE TABLE sale_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sale_id INT NOT NULL,
    medicine_id INT NOT NULL,
    medicine_name VARCHAR(150) NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    subtotal DECIMAL(10,2) NOT NULL,
    CONSTRAINT fk_sale_items_sale
        FOREIGN KEY (sale_id) REFERENCES sales(id)
        ON DELETE CASCADE,
    CONSTRAINT fk_sale_items_medicine
        FOREIGN KEY (medicine_id) REFERENCES medicines(id)
        ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ================================================================
-- Sample data
-- ================================================================

-- Default login: username = admin , password = admin123
INSERT INTO users (username, password, full_name, role) VALUES
('admin', 'admin123', 'System Administrator', 'admin');

INSERT INTO medicines (name, category, manufacturer, batch_no, quantity, unit_price, reorder_level, expiry_date) VALUES
('Paracetamol 500mg', 'Analgesic', 'Cipla Ltd', 'B10012', 150, 2.50, 20, '2027-05-15'),
('Amoxicillin 250mg', 'Antibiotic', 'Sun Pharma', 'B10045', 80, 6.75, 15, '2026-11-30'),
('Cetirizine 10mg', 'Antihistamine', 'Dr. Reddy', 'B10078', 200, 1.80, 25, '2027-02-20'),
('Ibuprofen 400mg', 'Analgesic', 'Cipla Ltd', 'B10099', 12, 3.20, 20, '2026-08-10'),
('Omeprazole 20mg', 'Antacid', 'Zydus', 'B10120', 60, 5.40, 10, '2027-01-05'),
('Metformin 500mg', 'Antidiabetic', 'Sun Pharma', 'B10133', 5, 4.10, 15, '2026-07-25'),
('Aspirin 75mg', 'Analgesic', 'Bayer', 'B10156', 90, 1.20, 20, '2025-12-01'),
('Vitamin C 500mg', 'Supplement', 'HealthVit', 'B10177', 300, 2.00, 30, '2027-09-10');

-- Sample completed sale
INSERT INTO sales (invoice_no, customer_name, customer_phone, total_amount, sale_date) VALUES
('INV-00001', 'Ravi Kumar', '9876543210', 22.75, '2026-06-20 10:15:00');

INSERT INTO sale_items (sale_id, medicine_id, medicine_name, quantity, unit_price, subtotal) VALUES
(1, 1, 'Paracetamol 500mg', 5, 2.50, 12.50),
(1, 3, 'Cetirizine 10mg', 3, 1.80, 5.40),
(1, 5, 'Omeprazole 20mg', 1, 5.40, 5.40);

SELECT * FROM medicines;