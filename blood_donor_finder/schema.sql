-- Emergency Blood Donor Finder : database schema
CREATE DATABASE IF NOT EXISTS blood_donor_db;
USE blood_donor_db;

CREATE TABLE IF NOT EXISTS users (
  user_id       INT AUTO_INCREMENT PRIMARY KEY,
  username      VARCHAR(40) NOT NULL UNIQUE,
  salt          CHAR(32)    NOT NULL,
  password_hash CHAR(64)    NOT NULL,
  created_on    DATE        NOT NULL
);

CREATE TABLE IF NOT EXISTS donors (
  donor_id           INT AUTO_INCREMENT PRIMARY KEY,
  donor_code         VARCHAR(15) NOT NULL UNIQUE,
  age                INT         NOT NULL CHECK (age BETWEEN 18 AND 65),
  city               VARCHAR(40) NOT NULL,
  blood_group        ENUM('A+','A-','B+','B-','AB+','AB-','O+','O-') NOT NULL,
  contact_no         VARCHAR(15) NOT NULL,
  last_donation_date DATE NULL,
  available          ENUM('YES','NO') NOT NULL DEFAULT 'YES',
  consent_given      ENUM('YES','NO') NOT NULL
);

CREATE TABLE IF NOT EXISTS requests (
  request_id     INT AUTO_INCREMENT PRIMARY KEY,
  request_date   DATE        NOT NULL,
  patient_code   VARCHAR(15) NOT NULL,
  blood_group    ENUM('A+','A-','B+','B-','AB+','AB-','O+','O-') NOT NULL,
  city           VARCHAR(40) NOT NULL,
  units_needed   INT         NOT NULL CHECK (units_needed > 0),
  units_received INT         NOT NULL DEFAULT 0,
  status         ENUM('OPEN','FULFILLED','CANCELLED') NOT NULL DEFAULT 'OPEN'
);
