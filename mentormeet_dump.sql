CREATE DATABASE  IF NOT EXISTS `mentormeet` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;
USE `mentormeet`;
-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: mentormeet
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `consultation_requests`
--

DROP TABLE IF EXISTS `consultation_requests`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `consultation_requests` (
  `request_id` int NOT NULL AUTO_INCREMENT,
  `slot_id` int NOT NULL,
  `student_id` int NOT NULL,
  `purpose` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `active_slot_id` int DEFAULT NULL,
  `reject_reason` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `lecturer_notes` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime NOT NULL,
  `updated_at` datetime NOT NULL,
  PRIMARY KEY (`request_id`),
  UNIQUE KEY `active_slot_id` (`active_slot_id`),
  KEY `slot_id` (`slot_id`),
  KEY `student_id` (`student_id`),
  CONSTRAINT `consultation_requests_ibfk_1` FOREIGN KEY (`slot_id`) REFERENCES `consultation_slots` (`slot_id`),
  CONSTRAINT `consultation_requests_ibfk_2` FOREIGN KEY (`student_id`) REFERENCES `users` (`user_id`)
) ENGINE=InnoDB AUTO_INCREMENT=36 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `consultation_requests`
--

LOCK TABLES `consultation_requests` WRITE;
/*!40000 ALTER TABLE `consultation_requests` DISABLE KEYS */;
INSERT INTO `consultation_requests` VALUES (1,8,2,'Discuss final year project topic','COMPLETED',NULL,NULL,NULL,'2026-12-13 22:15:20','2026-12-18 16:58:10'),(2,9,2,'Career advice','COMPLETED',NULL,NULL,'Advised to narrow the scope.','2026-12-13 22:15:20','2026-12-13 22:15:20'),(3,10,3,'Assignment feedback','COMPLETED',NULL,NULL,'Advised to narrow the scope.','2026-12-13 22:15:20','2026-12-13 22:15:20'),(4,11,3,'Database design review','REJECTED',NULL,NULL,NULL,'2026-12-13 22:15:20','2026-12-14 22:57:44'),(5,12,2,'Exam preparation','CANCELLED',NULL,NULL,NULL,'2026-12-13 22:15:20','2026-12-14 22:51:40'),(6,13,3,'Internship letter','REJECTED',NULL,'Please email me instead.',NULL,'2026-12-13 22:15:20','2026-12-13 22:15:20'),(7,2,2,'Discuss group project','COMPLETED',NULL,NULL,NULL,'2026-12-14 22:51:10','2026-12-18 17:54:58'),(8,3,3,'Discuss my project proposal','CANCELLED',NULL,NULL,NULL,'2026-12-18 17:29:51','2026-12-18 17:54:08'),(12,14,2,'Discuss project details','CANCELLED',NULL,NULL,NULL,'2026-12-18 17:56:44','2026-12-18 17:57:28'),(13,14,2,'Discuss project details','CANCELLED',NULL,NULL,NULL,'2026-12-18 17:57:47','2026-12-18 17:58:13'),(14,14,2,'Discuss project details','REJECTED',NULL,NULL,NULL,'2026-12-18 17:58:33','2026-12-18 21:49:24'),(15,14,2,'Discuss project','CANCELLED',NULL,NULL,NULL,'2026-12-18 21:51:50','2026-12-18 22:10:14'),(16,16,3,'Discuss pass year paper','COMPLETED',NULL,NULL,NULL,'2026-12-18 22:12:12','2026-12-18 22:50:36'),(17,17,2,'Discuss assignment 2','CANCELLED',NULL,NULL,NULL,'2026-12-18 23:04:59','2026-12-18 23:36:07'),(21,17,3,'Discuss Assignment 2','APPROVED',17,NULL,NULL,'2026-12-18 23:37:23','2026-12-18 23:40:46'),(27,3,3,'Discuss assignment 2','APPROVED',3,NULL,NULL,'2026-12-19 00:01:43','2026-12-19 00:01:58'),(28,14,2,'Discuss project phase3','APPROVED',14,NULL,NULL,'2026-12-19 00:04:41','2026-12-19 00:05:25'),(34,11,2,'Discuss Assignment 3','PENDING',11,NULL,NULL,'2026-12-22 11:48:10','2026-12-22 11:48:10'),(35,18,2,'Discuss assignment 2','CANCELLED',NULL,NULL,NULL,'2026-12-23 14:56:01','2026-12-23 14:56:17');
/*!40000 ALTER TABLE `consultation_requests` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `consultation_slots`
--

DROP TABLE IF EXISTS `consultation_slots`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `consultation_slots` (
  `slot_id` int NOT NULL AUTO_INCREMENT,
  `lecturer_id` int NOT NULL,
  `slot_date` date NOT NULL,
  `start_time` time NOT NULL,
  `end_time` time NOT NULL,
  `consultation_type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `location` varchar(120) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `meeting_link` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `is_booked` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`slot_id`),
  KEY `lecturer_id` (`lecturer_id`),
  CONSTRAINT `consultation_slots_ibfk_1` FOREIGN KEY (`lecturer_id`) REFERENCES `users` (`user_id`)
) ENGINE=InnoDB AUTO_INCREMENT=20 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `consultation_slots`
--

LOCK TABLES `consultation_slots` WRITE;
/*!40000 ALTER TABLE `consultation_slots` DISABLE KEYS */;
INSERT INTO `consultation_slots` VALUES (2,4,'2026-12-15','09:00:00','09:30:00','FACE_TO_FACE','Room B2-05',NULL,1,'2026-12-13 22:15:20'),(3,4,'2026-12-23','14:00:00','14:30:00','FACE_TO_FACE','Room B2-05',NULL,1,'2026-12-13 22:15:20'),(4,5,'2026-12-30','12:00:00','14:30:00','FACE_TO_FACE','Room B2-05',NULL,0,'2026-12-13 22:15:20'),(5,5,'2026-12-15','11:00:00','11:30:00','ONLINE',NULL,'https://meet.example.com/siti-office-hours',0,'2026-12-13 22:15:20'),(6,6,'2026-12-16','15:00:00','15:30:00','FACE_TO_FACE','Room C3-01',NULL,0,'2026-12-13 22:15:20'),(7,6,'2026-12-17','10:00:00','10:30:00','FACE_TO_FACE','Room C3-01',NULL,0,'2026-12-13 22:15:20'),(8,4,'2026-12-12','10:00:00','10:30:00','FACE_TO_FACE','Room B2-05',NULL,1,'2026-12-13 22:15:20'),(9,6,'2026-12-10','09:00:00','09:30:00','FACE_TO_FACE','Room C3-01',NULL,1,'2026-12-13 22:15:20'),(10,5,'2026-12-11','11:00:00','11:30:00','ONLINE',NULL,'https://meet.example.com/siti-office-hours',1,'2026-12-13 22:15:20'),(11,4,'2026-12-30','12:00:00','14:30:00','FACE_TO_FACE','Room B2-05',NULL,1,'2026-12-13 22:15:20'),(12,5,'2026-12-22','09:00:00','09:30:00','ONLINE',NULL,'https://meet.example.com/siti-office-hours',0,'2026-12-13 22:15:20'),(13,6,'2026-12-20','11:00:00','11:30:00','FACE_TO_FACE','Room C3-01',NULL,0,'2026-12-13 22:15:20'),(14,4,'2026-12-29','10:00:00','11:00:00','ONLINE',NULL,'https://meet.example.com/x',1,'2026-12-18 17:56:11'),(15,5,'2026-12-29','10:00:00','11:00:00','FACE_TO_FACE','Room B3-01',NULL,0,'2026-12-18 18:00:56'),(16,4,'2026-12-18','22:15:00','23:00:00','ONLINE',NULL,'https://meet.google.com/',1,'2026-12-18 22:11:33'),(17,4,'2026-12-26','15:00:00','16:00:00','FACE_TO_FACE','Room B2-05',NULL,1,'2026-12-18 23:04:00'),(18,4,'2026-12-31','16:00:00','17:30:00','FACE_TO_FACE','Room BTA-07',NULL,0,'2026-12-19 00:08:48'),(19,5,'2026-12-31','09:00:00','11:00:00','FACE_TO_FACE','Room Bta-7',NULL,0,'2026-12-23 17:58:05');
/*!40000 ALTER TABLE `consultation_slots` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `notifications`
--

DROP TABLE IF EXISTS `notifications`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `notifications` (
  `notification_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `request_id` int DEFAULT NULL,
  `message` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_read` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`notification_id`),
  KEY `user_id` (`user_id`),
  KEY `request_id` (`request_id`),
  CONSTRAINT `notifications_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`),
  CONSTRAINT `notifications_ibfk_2` FOREIGN KEY (`request_id`) REFERENCES `consultation_requests` (`request_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `notifications`
--

LOCK TABLES `notifications` WRITE;
/*!40000 ALTER TABLE `notifications` DISABLE KEYS */;
/*!40000 ALTER TABLE `notifications` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `user_id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `email` varchar(120) COLLATE utf8mb4_unicode_ci NOT NULL,
  `password_hash` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `role` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `matric_no` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `staff_no` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL,
  PRIMARY KEY (`user_id`),
  UNIQUE KEY `email` (`email`),
  UNIQUE KEY `matric_no` (`matric_no`),
  UNIQUE KEY `staff_no` (`staff_no`)
) ENGINE=InnoDB AUTO_INCREMENT=14 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'System Admin','admin@mentormeet.com','scrypt:32768:8:1$udy8XFvP4UUzLu84$babd6c245bae8f67d49324057fd84c33bf7d7b1bfbc5ffc5bd0aac2de93103f23e97fa9d760ef94cdf2ddaedd7c56e28a14d5da3205b28187868c3212de33135','ADMIN',NULL,NULL,1,'2026-12-13 22:15:20'),(2,'Aina Sofea','aina@student.mentormeet.com','scrypt:32768:8:1$pJzV5ZOsosijfpDb$dc57050a5e0cab832eb45363a8ec8e327a5ec3e0c8ffbcb60582b292796d0e52cf9c3ebb30968de9c3c11680f5957ce9b5d0fb4f9aeced0bf2742e70c3153539','STUDENT','S1001',NULL,1,'2026-12-13 22:15:20'),(3,'Daniel Tan','daniel@student.mentormeet.com','scrypt:32768:8:1$IM6u7MMGjeCkpOxH$07a5b95c7a419ce8550567041fe880f43ca086f728ad65b69a0c3d86ad433775942c1d00ecdf20061746213208b2d95c7ae89387ac83a0c66f516834a368bdfb','STUDENT','S1002',NULL,0,'2026-12-13 22:15:20'),(4,'Dr. Lim Wei','lim@mentormeet.com','scrypt:32768:8:1$DSG1j7Fu5MUpmbJF$d3182dfdbc6532197daab8a03bfb0df075b4fcd0563722d573c9768eba6f80235393c6bc4ecb2ebbe9a9f2b035fb3dffa4537cbaa78ed8656b1bde2abee1684b','LECTURER',NULL,'L2001',1,'2026-12-13 22:15:20'),(5,'Ms. Siti Aminah','siti@mentormeet.com','scrypt:32768:8:1$DP1iqUrf1w21vo47$b1bc9f09a3ee2ecc62a9c1f9ca6856c8b42cfb08f50e698f8f6a1291c9e44e50d147bc4a75d7ee77a6687d0416b3875c7fac3a3c1c0b8cf93d11ac94fa930b83','LECTURER',NULL,'L2002',1,'2026-12-13 22:15:20'),(6,'Mr. Raj Kumar','raj@mentormeet.com','scrypt:32768:8:1$Zh3UuBparlCBX30H$fb98960c0d9b72c601817f969510cab09f4cc14150ca5c05e7b13116bde3a4b989563a0db325b16a2f58d172f5ff742afb11e0a38422698cea7d4856c9e166d7','LECTURER',NULL,'L2003',1,'2026-12-13 22:15:20'),(10,'THAM WEN YI','tham_wen_yi@gws.uum.edu.my','scrypt:32768:8:1$H5xLUoSRxPy8xijp$4dbc9cf8d2d082d907ab8b80d50dd4aac87b4e0e64298dc3ae5a6fcb2e3ab8fa629e1d3f9fa6f95d3a0db15c164516b1dd2aeebeb07e36e59142a810814f9d1c','STUDENT','311457',NULL,1,'2026-12-23 12:20:01'),(11,'Zaff','zaff@gmail.com','scrypt:32768:8:1$iRWngRJuFMCcSykS$7f7ea8a613165e15e84f271b36e9ba6437b25b724682fba259a366c9d8a2c3da34a68e16b7b41959f9b2d1ff3d498325745f44d8948740dcd90a558d5e7c6417','STUDENT','388517',NULL,0,'2026-12-23 12:38:04'),(13,'Zaff','zaff11@gmail.com','scrypt:32768:8:1$FD8DM4zjZpZBlhXY$4ffcdf8f182ec8acf2d79aba49070a6620a40ca0b40c0360dfd5fe9c00eab40c6d5fdbffaf1b2008d46fd54d79724491eeda64ae5d7a39e348715030f47d7198','STUDENT','244792',NULL,0,'2026-12-23 17:55:25');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-29 12:21:15
