-- MentorMeet schema for MySQL 8 (generated from models.py).
-- Run this in MySQL Workbench, OR simply run `python seed.py` which creates the same tables.
CREATE DATABASE IF NOT EXISTS mentormeet CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE mentormeet;

CREATE TABLE users (
	user_id INTEGER NOT NULL AUTO_INCREMENT, 
	name VARCHAR(100) NOT NULL, 
	email VARCHAR(120) NOT NULL, 
	password_hash VARCHAR(255) NOT NULL, 
	`role` VARCHAR(20) NOT NULL, 
	matric_no VARCHAR(20), 
	staff_no VARCHAR(20), 
	is_active BOOL NOT NULL, 
	created_at DATETIME NOT NULL, 
	PRIMARY KEY (user_id), 
	UNIQUE (email), 
	UNIQUE (matric_no), 
	UNIQUE (staff_no)
);

CREATE TABLE consultation_slots (
	slot_id INTEGER NOT NULL AUTO_INCREMENT, 
	lecturer_id INTEGER NOT NULL, 
	slot_date DATE NOT NULL, 
	start_time TIME NOT NULL, 
	end_time TIME NOT NULL, 
	consultation_type VARCHAR(20) NOT NULL, 
	location VARCHAR(120), 
	meeting_link VARCHAR(255), 
	is_booked BOOL NOT NULL, 
	created_at DATETIME NOT NULL, 
	PRIMARY KEY (slot_id), 
	FOREIGN KEY(lecturer_id) REFERENCES users (user_id)
);

CREATE TABLE consultation_requests (
	request_id INTEGER NOT NULL AUTO_INCREMENT, 
	slot_id INTEGER NOT NULL, 
	student_id INTEGER NOT NULL, 
	purpose VARCHAR(255) NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	active_slot_id INTEGER, 
	reject_reason VARCHAR(255), 
	lecturer_notes VARCHAR(500), 
	created_at DATETIME NOT NULL, 
	updated_at DATETIME NOT NULL, 
	PRIMARY KEY (request_id), 
	FOREIGN KEY(slot_id) REFERENCES consultation_slots (slot_id), 
	FOREIGN KEY(student_id) REFERENCES users (user_id), 
	UNIQUE (active_slot_id)
);

CREATE TABLE notifications (
	notification_id INTEGER NOT NULL AUTO_INCREMENT, 
	user_id INTEGER NOT NULL, 
	request_id INTEGER, 
	message VARCHAR(255) NOT NULL, 
	is_read BOOL NOT NULL, 
	created_at DATETIME NOT NULL, 
	PRIMARY KEY (notification_id), 
	FOREIGN KEY(user_id) REFERENCES users (user_id), 
	FOREIGN KEY(request_id) REFERENCES consultation_requests (request_id)
);
