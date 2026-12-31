mysqldump: [Warning] Using a password on the command line interface can be insecure.
-- 演示数据已清理：仅保留表结构与证型知识库（syndrome_types / syndrome_symptom_rules）。
-- 患者等业务演示数据请通过 database/init_db.py 与 seed_syndrome_data.py 生成。
-- MySQL dump 10.13  Distrib 5.7.43, for Linux (x86_64)
--
-- Host: localhost    Database: demosql
-- ------------------------------------------------------
-- Server version	5.7.43-log

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;
mysqldump: Error: 'Access denied; you need (at least one of) the PROCESS privilege(s) for this operation' when trying to dump tablespaces

--
-- Table structure for table `doctor_feedback`
--

DROP TABLE IF EXISTS `doctor_feedback`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `doctor_feedback` (
  `feedback_id` int(11) NOT NULL AUTO_INCREMENT,
  `record_id` int(11) NOT NULL,
  `doctor_id` int(11) NOT NULL,
  `system_diagnosis_id` int(11) NOT NULL,
  `agreement_level` enum('完全同意','部分同意','不同意','不确定') NOT NULL,
  `doctor_diagnosis` text COMMENT '医生自己的诊断',
  `comments` text COMMENT '医生评价和建议',
  `feedback_time` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`feedback_id`),
  UNIQUE KEY `uk_record_feedback` (`record_id`,`doctor_id`),
  KEY `doctor_id` (`doctor_id`),
  KEY `system_diagnosis_id` (`system_diagnosis_id`),
  KEY `idx_agreement_level` (`agreement_level`),
  CONSTRAINT `doctor_feedback_ibfk_1` FOREIGN KEY (`record_id`) REFERENCES `medical_records` (`record_id`) ON DELETE CASCADE,
  CONSTRAINT `doctor_feedback_ibfk_2` FOREIGN KEY (`doctor_id`) REFERENCES `users` (`user_id`),
  CONSTRAINT `doctor_feedback_ibfk_3` FOREIGN KEY (`system_diagnosis_id`) REFERENCES `system_diagnosis` (`diagnosis_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `doctor_feedback`
--

LOCK TABLES `doctor_feedback` WRITE;
/*!40000 ALTER TABLE `doctor_feedback` DISABLE KEYS */;
/*!40000 ALTER TABLE `doctor_feedback` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `face_diagnosis_labels`
--

DROP TABLE IF EXISTS `face_diagnosis_labels`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `face_diagnosis_labels` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `image_path` varchar(500) NOT NULL,
  `spirit_eyes` varchar(20) DEFAULT NULL,
  `spirit_complexion` varchar(20) DEFAULT NULL,
  `spirit_overall` text,
  `face_color` varchar(10) DEFAULT NULL,
  `face_color_detail` varchar(50) DEFAULT NULL,
  `face_color_region` varchar(100) DEFAULT NULL,
  `face_shape` varchar(20) DEFAULT NULL,
  `face_muscle` varchar(20) DEFAULT NULL,
  `face_edema` tinyint(1) DEFAULT '0',
  `face_edema_location` varchar(100) DEFAULT NULL,
  `eyelid_status` varchar(20) DEFAULT NULL,
  `nasal_tip_color` varchar(20) DEFAULT NULL,
  `nasal_tip_acne` tinyint(1) DEFAULT '0',
  `lip_color` varchar(20) DEFAULT NULL,
  `lip_moisture` varchar(20) DEFAULT NULL,
  `tongue_visible` tinyint(1) DEFAULT '0',
  `tongue_color` varchar(50) DEFAULT NULL,
  `tongue_coating` varchar(50) DEFAULT NULL,
  `skin_texture` varchar(20) DEFAULT NULL,
  `skin_acne` tinyint(1) DEFAULT '0',
  `skin_acne_location` varchar(100) DEFAULT NULL,
  `skin_spots` tinyint(1) DEFAULT '0',
  `skin_spots_location` varchar(100) DEFAULT NULL,
  `skin_other` text,
  `annotator` varchar(100) DEFAULT NULL,
  `notes` text,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `face_diagnosis_labels`
--

LOCK TABLES `face_diagnosis_labels` WRITE;
/*!40000 ALTER TABLE `face_diagnosis_labels` DISABLE KEYS */;
/*!40000 ALTER TABLE `face_diagnosis_labels` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `image_features`
--

DROP TABLE IF EXISTS `image_features`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `image_features` (
  `feature_id` int(11) NOT NULL AUTO_INCREMENT,
  `data_id` int(11) NOT NULL COMMENT '对应的图像数据',
  `record_id` int(11) NOT NULL COMMENT '所属病历',
  `feature_type` enum('ResNet特征','颜色直方图','纹理特征','舌体分割结果','其他') NOT NULL,
  `feature_data` json NOT NULL COMMENT '特征数据',
  `extraction_method` varchar(100) DEFAULT NULL COMMENT '特征提取方法',
  `extraction_time` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `image_analysis` json DEFAULT NULL COMMENT '图像分析结果，如舌色、舌苔厚度等',
  `feature_version` varchar(20) DEFAULT '1.0',
  PRIMARY KEY (`feature_id`),
  KEY `data_id` (`data_id`),
  KEY `idx_record_image_features` (`record_id`,`feature_type`),
  CONSTRAINT `image_features_ibfk_1` FOREIGN KEY (`data_id`) REFERENCES `multimodal_data` (`data_id`) ON DELETE CASCADE,
  CONSTRAINT `image_features_ibfk_2` FOREIGN KEY (`record_id`) REFERENCES `medical_records` (`record_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `image_features`
--

LOCK TABLES `image_features` WRITE;
/*!40000 ALTER TABLE `image_features` DISABLE KEYS */;
/*!40000 ALTER TABLE `image_features` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `medical_records`
--

DROP TABLE IF EXISTS `medical_records`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `medical_records` (
  `record_id` int(11) NOT NULL AUTO_INCREMENT,
  `record_code` varchar(20) NOT NULL COMMENT '病历号，如MR20240001001',
  `patient_id` int(11) NOT NULL,
  `doctor_id` int(11) NOT NULL COMMENT '接诊医生',
  `visit_time` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '就诊时间',
  `chief_complaint` text NOT NULL COMMENT '主诉',
  `history_of_present_illness` text COMMENT '现病史',
  `past_history` text COMMENT '既往史',
  `tongue_description` text COMMENT '舌诊文字描述',
  `pulse_description` text COMMENT '脉诊文字描述',
  `other_symptoms` text COMMENT '其他症状描述',
  `doctor_diagnosis` text COMMENT '医生诊断结论',
  `prescription` text COMMENT '处方',
  `notes` text COMMENT '备注',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`record_id`),
  UNIQUE KEY `record_code` (`record_code`),
  KEY `idx_record_code` (`record_code`),
  KEY `idx_patient_visit` (`patient_id`,`visit_time`),
  KEY `idx_doctor_visit` (`doctor_id`,`visit_time`),
  CONSTRAINT `medical_records_ibfk_1` FOREIGN KEY (`patient_id`) REFERENCES `patients` (`patient_id`) ON DELETE CASCADE,
  CONSTRAINT `medical_records_ibfk_2` FOREIGN KEY (`doctor_id`) REFERENCES `users` (`user_id`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `medical_records`
--

LOCK TABLES `medical_records` WRITE;
/*!40000 ALTER TABLE `medical_records` DISABLE KEYS */;
/*!40000 ALTER TABLE `medical_records` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `multimodal_data`
--

DROP TABLE IF EXISTS `multimodal_data`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `multimodal_data` (
  `data_id` int(11) NOT NULL AUTO_INCREMENT,
  `record_id` int(11) NOT NULL COMMENT '所属病历',
  `data_type` enum('舌诊图像','面诊图像','脉诊信号','其他图像','结构化文本') NOT NULL,
  `data_source` enum('系统采集','手动上传','历史导入') NOT NULL DEFAULT '系统采集',
  `file_path` varchar(500) NOT NULL COMMENT '文件存储路径',
  `file_name` varchar(255) NOT NULL,
  `file_size` int(11) DEFAULT NULL COMMENT '文件大小(字节)',
  `file_format` varchar(20) DEFAULT NULL COMMENT '文件格式: jpg, png, wav, txt等',
  `thumbnail_path` varchar(500) DEFAULT NULL COMMENT '缩略图路径',
  `description` varchar(500) DEFAULT NULL COMMENT '数据描述',
  `capture_time` timestamp NULL DEFAULT NULL COMMENT '采集时间',
  `is_processed` tinyint(1) DEFAULT '0' COMMENT '是否已处理',
  `processing_time` timestamp NULL DEFAULT NULL COMMENT '处理时间',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `metadata` json DEFAULT NULL COMMENT '元数据，如图像分辨率、信号采样率等',
  PRIMARY KEY (`data_id`),
  KEY `idx_record_type` (`record_id`,`data_type`),
  KEY `idx_data_type` (`data_type`),
  KEY `idx_is_processed` (`is_processed`),
  CONSTRAINT `multimodal_data_ibfk_1` FOREIGN KEY (`record_id`) REFERENCES `medical_records` (`record_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `multimodal_data`
--

LOCK TABLES `multimodal_data` WRITE;
/*!40000 ALTER TABLE `multimodal_data` DISABLE KEYS */;
/*!40000 ALTER TABLE `multimodal_data` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `patients`
--

DROP TABLE IF EXISTS `patients`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `patients` (
  `patient_id` int(11) NOT NULL AUTO_INCREMENT,
  `patient_code` varchar(20) NOT NULL COMMENT '患者编号，如P20240001',
  `name` varchar(50) NOT NULL,
  `gender` enum('男','女','未知') NOT NULL,
  `birth_date` date DEFAULT NULL,
  `age` tinyint(3) unsigned DEFAULT NULL,
  `id_card` varchar(18) DEFAULT NULL COMMENT '身份证号',
  `phone` varchar(20) DEFAULT NULL,
  `address` varchar(200) DEFAULT NULL,
  `created_by` int(11) NOT NULL COMMENT '创建医生ID',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `medical_history_summary` text COMMENT '既往病史摘要',
  `chief_complaint` text COMMENT '主诉',
  `present_illness` text COMMENT '现病史',
  `past_history` text COMMENT '既往史',
  PRIMARY KEY (`patient_id`),
  UNIQUE KEY `patient_code` (`patient_code`),
  UNIQUE KEY `id_card` (`id_card`),
  KEY `created_by` (`created_by`),
  KEY `idx_patient_code` (`patient_code`),
  KEY `idx_name` (`name`),
  KEY `idx_created_at` (`created_at`),
  CONSTRAINT `patients_ibfk_1` FOREIGN KEY (`created_by`) REFERENCES `users` (`user_id`)
) ENGINE=InnoDB AUTO_INCREMENT=17 DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `patients`
--

LOCK TABLES `patients` WRITE;
/*!40000 ALTER TABLE `patients` DISABLE KEYS */;
/*!40000 ALTER TABLE `patients` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `symptom_detection_results`
--

DROP TABLE IF EXISTS `symptom_detection_results`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `symptom_detection_results` (
  `detection_id` int(11) NOT NULL AUTO_INCREMENT,
  `diagnosis_id` int(11) NOT NULL,
  `symptom_id` int(11) NOT NULL,
  `detected_by` enum('文本分析','图像分析','规则匹配','综合') NOT NULL,
  `confidence` float DEFAULT NULL COMMENT '检测置信度',
  `source_evidence` text COMMENT '来源证据，如从哪句话识别出',
  PRIMARY KEY (`detection_id`),
  KEY `symptom_id` (`symptom_id`),
  KEY `idx_diagnosis_symptom` (`diagnosis_id`,`symptom_id`),
  CONSTRAINT `symptom_detection_results_ibfk_1` FOREIGN KEY (`diagnosis_id`) REFERENCES `system_diagnosis` (`diagnosis_id`) ON DELETE CASCADE,
  CONSTRAINT `symptom_detection_results_ibfk_2` FOREIGN KEY (`symptom_id`) REFERENCES `symptoms` (`symptom_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `symptom_detection_results`
--

LOCK TABLES `symptom_detection_results` WRITE;
/*!40000 ALTER TABLE `symptom_detection_results` DISABLE KEYS */;
/*!40000 ALTER TABLE `symptom_detection_results` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `symptoms`
--

DROP TABLE IF EXISTS `symptoms`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `symptoms` (
  `symptom_id` int(11) NOT NULL AUTO_INCREMENT,
  `symptom_code` varchar(20) NOT NULL COMMENT '症状编码',
  `symptom_name` varchar(100) NOT NULL COMMENT '症状名称',
  `symptom_category` varchar(50) DEFAULT NULL COMMENT '症状类别',
  `description` text COMMENT '症状描述',
  `is_common` tinyint(1) DEFAULT '1' COMMENT '是否为常见症状',
  `reference_source` varchar(200) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`symptom_id`),
  UNIQUE KEY `symptom_code` (`symptom_code`),
  UNIQUE KEY `symptom_name` (`symptom_name`),
  KEY `idx_symptom_code` (`symptom_code`)
) ENGINE=InnoDB AUTO_INCREMENT=116 DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `symptoms`
--

LOCK TABLES `symptoms` WRITE;
/*!40000 ALTER TABLE `symptoms` DISABLE KEYS */;
/*!40000 ALTER TABLE `symptoms` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `syndrome_diagnosis_results`
--

DROP TABLE IF EXISTS `syndrome_diagnosis_results`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `syndrome_diagnosis_results` (
  `result_id` int(11) NOT NULL AUTO_INCREMENT,
  `diagnosis_id` int(11) NOT NULL,
  `syndrome_id` int(11) NOT NULL,
  `confidence` float NOT NULL COMMENT '该证型的置信度(0-1)',
  `ranking` tinyint(4) NOT NULL COMMENT '排名，1表示最可能',
  `supporting_evidence` json DEFAULT NULL COMMENT '支持证据，如{症状:[],舌象特征:[],权重:[]}',
  `rule_based_score` float DEFAULT NULL COMMENT '基于规则的得分',
  `model_based_score` float DEFAULT NULL COMMENT '基于模型的得分',
  `final_score` float DEFAULT NULL COMMENT '综合得分',
  PRIMARY KEY (`result_id`),
  UNIQUE KEY `uk_diagnosis_syndrome` (`diagnosis_id`,`syndrome_id`),
  KEY `syndrome_id` (`syndrome_id`),
  KEY `idx_diagnosis_ranking` (`diagnosis_id`,`ranking`),
  CONSTRAINT `syndrome_diagnosis_results_ibfk_1` FOREIGN KEY (`diagnosis_id`) REFERENCES `system_diagnosis` (`diagnosis_id`) ON DELETE CASCADE,
  CONSTRAINT `syndrome_diagnosis_results_ibfk_2` FOREIGN KEY (`syndrome_id`) REFERENCES `syndrome_types` (`syndrome_id`)
) ENGINE=InnoDB AUTO_INCREMENT=261 DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `syndrome_diagnosis_results`
--

LOCK TABLES `syndrome_diagnosis_results` WRITE;
/*!40000 ALTER TABLE `syndrome_diagnosis_results` DISABLE KEYS */;
/*!40000 ALTER TABLE `syndrome_diagnosis_results` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `syndrome_symptom_rules`
--

DROP TABLE IF EXISTS `syndrome_symptom_rules`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `syndrome_symptom_rules` (
  `rule_id` int(11) NOT NULL AUTO_INCREMENT,
  `syndrome_id` int(11) NOT NULL,
  `symptom_id` int(11) NOT NULL,
  `weight` float DEFAULT '1' COMMENT '权重，表示该症状对证型的重要程度',
  `necessity_level` enum('必要','重要','辅助','参考') DEFAULT '参考' COMMENT '必要性级别',
  `source` varchar(100) DEFAULT NULL COMMENT '规则来源，如《中医诊断学》',
  `page_number` varchar(20) DEFAULT NULL COMMENT '页码',
  `created_by` int(11) DEFAULT NULL COMMENT '创建者',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `is_active` tinyint(1) DEFAULT '1',
  PRIMARY KEY (`rule_id`),
  UNIQUE KEY `uk_syndrome_symptom` (`syndrome_id`,`symptom_id`),
  KEY `symptom_id` (`symptom_id`),
  KEY `created_by` (`created_by`),
  KEY `idx_syndrome_weight` (`syndrome_id`,`weight`),
  CONSTRAINT `syndrome_symptom_rules_ibfk_1` FOREIGN KEY (`syndrome_id`) REFERENCES `syndrome_types` (`syndrome_id`) ON DELETE CASCADE,
  CONSTRAINT `syndrome_symptom_rules_ibfk_2` FOREIGN KEY (`symptom_id`) REFERENCES `symptoms` (`symptom_id`) ON DELETE CASCADE,
  CONSTRAINT `syndrome_symptom_rules_ibfk_3` FOREIGN KEY (`created_by`) REFERENCES `users` (`user_id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=148 DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `syndrome_symptom_rules`
--

LOCK TABLES `syndrome_symptom_rules` WRITE;
/*!40000 ALTER TABLE `syndrome_symptom_rules` DISABLE KEYS */;
INSERT INTO `syndrome_symptom_rules` VALUES (6,18,66,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(7,18,67,2.5,'必要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(8,18,76,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(9,18,107,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(10,18,99,1,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(11,19,66,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(12,19,73,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(13,19,79,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(14,19,80,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(15,19,108,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(16,19,101,1,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(17,19,105,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(18,20,70,2.5,'必要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(19,20,71,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(20,20,97,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(21,20,109,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(22,20,100,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(23,21,66,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(24,21,73,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(25,21,79,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(26,21,90,1,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(27,21,96,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(28,21,113,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(29,21,101,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(30,22,71,2.5,'必要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(31,22,72,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(32,22,78,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(33,22,87,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(34,22,82,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(35,22,114,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(36,22,100,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(37,23,75,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(38,23,77,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(39,23,82,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(40,23,83,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(41,23,78,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(42,23,114,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(43,23,100,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(44,24,68,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(45,24,69,2.5,'必要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(46,24,74,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(47,24,75,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(48,24,83,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(49,24,93,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(50,24,110,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(51,24,99,2.5,'必要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(52,25,70,2.5,'必要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(53,25,71,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(54,25,93,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(55,25,97,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(56,25,98,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(57,25,88,1,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(58,25,109,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(59,25,100,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(60,26,85,2.5,'必要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(61,26,88,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(62,26,92,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(63,26,84,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(64,26,86,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(65,26,111,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(66,27,102,2.5,'必要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(67,27,85,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(68,27,75,1,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(69,27,112,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(70,27,77,1,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(71,28,82,2.5,'必要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(72,28,71,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(73,28,84,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(74,28,72,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(75,28,114,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(76,28,100,1,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(77,29,83,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(78,29,86,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(79,29,80,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(80,29,96,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(81,29,79,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(82,29,105,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(83,29,101,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(84,30,85,2.5,'必要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(85,30,86,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(86,30,84,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(87,30,75,1,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(88,30,83,1,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(89,30,92,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(90,30,111,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(91,31,75,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(92,31,79,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(93,31,80,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(94,31,86,2.5,'必要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(95,31,83,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(96,31,90,1,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(97,31,96,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(98,31,101,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(99,32,87,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(100,32,88,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(101,32,89,2.5,'必要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(102,32,71,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(103,32,94,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(104,32,103,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(105,32,106,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(106,32,115,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(107,33,88,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(108,33,87,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(109,33,89,1,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(110,33,91,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(111,33,80,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(112,33,104,2.5,'必要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(113,33,113,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(114,34,71,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(115,34,72,2.5,'必要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(116,34,84,1,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(117,34,114,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(118,34,100,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(119,35,66,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(120,35,73,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(121,35,84,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(122,35,90,1,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(123,35,113,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(124,35,101,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(125,36,93,2.5,'必要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(126,36,75,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(127,36,83,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(128,36,68,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(129,36,69,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(130,36,110,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(131,36,99,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(132,37,70,2.5,'必要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(133,37,93,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(134,37,71,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(135,37,98,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(136,37,94,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(137,37,109,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(138,37,100,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(139,38,82,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(140,38,83,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(141,38,87,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(142,38,71,2,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(143,38,88,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(144,38,89,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(145,38,114,1.5,'重要','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(146,38,100,1,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1),(147,38,103,1.5,'辅助','《中医诊断学》',NULL,NULL,'2026-05-10 14:47:20',1);
/*!40000 ALTER TABLE `syndrome_symptom_rules` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `syndrome_types`
--

DROP TABLE IF EXISTS `syndrome_types`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `syndrome_types` (
  `syndrome_id` int(11) NOT NULL AUTO_INCREMENT,
  `syndrome_code` varchar(20) NOT NULL COMMENT '证型编码，如YX01',
  `syndrome_name` varchar(100) NOT NULL COMMENT '证型名称',
  `syndrome_category` varchar(50) NOT NULL,
  `description` text COMMENT '证型描述',
  `common_symptoms` text COMMENT '常见症状',
  `tongue_manifestation` text COMMENT '舌象表现',
  `pulse_manifestation` text COMMENT '脉象表现',
  `treatment_principle` text COMMENT '治则',
  `reference_source` varchar(200) DEFAULT NULL COMMENT '参考文献',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `is_active` tinyint(1) DEFAULT '1',
  PRIMARY KEY (`syndrome_id`),
  UNIQUE KEY `syndrome_code` (`syndrome_code`),
  UNIQUE KEY `syndrome_name` (`syndrome_name`),
  KEY `idx_syndrome_code` (`syndrome_code`),
  KEY `idx_syndrome_category` (`syndrome_category`)
) ENGINE=InnoDB AUTO_INCREMENT=39 DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `syndrome_types`
--

LOCK TABLES `syndrome_types` WRITE;
/*!40000 ALTER TABLE `syndrome_types` DISABLE KEYS */;
INSERT INTO `syndrome_types` VALUES (18,'BG01','表寒证','八纲辨证','风寒之邪侵袭肌表所致的证候',NULL,'舌淡红，苔薄白','脉浮紧','辛温解表','《中医诊断学·八纲辨证》','2026-05-10 14:42:25',1),(19,'BG02','表热证','八纲辨证','风热之邪侵袭肌表所致的证候',NULL,'舌尖红，苔薄黄','脉浮数','辛凉解表','《中医诊断学·八纲辨证》','2026-05-10 14:42:25',1),(20,'BG03','里寒证','八纲辨证','寒邪内侵脏腑或阳气不足所致的证候',NULL,'舌淡苔白滑','脉沉迟','温里散寒','《中医诊断学·八纲辨证》','2026-05-10 14:42:25',1),(21,'BG04','里热证','八纲辨证','热邪内炽或阴虚阳亢所致的证候',NULL,'舌红苔黄','脉洪数或滑数','清热泻火','《中医诊断学·八纲辨证》','2026-05-10 14:42:25',1),(22,'QJ01','气虚证','气血津液辨证','元气不足，脏腑功能减退所致的证候',NULL,'舌淡胖，边有齿痕，苔薄白','脉虚无力','补气','《中医诊断学·气血津液辨证》','2026-05-10 14:42:25',1),(23,'QJ02','血虚证','气血津液辨证','血液亏虚，不能濡养脏腑经络所致的证候',NULL,'舌淡白，苔薄白','脉细无力','补血养血','《中医诊断学·气血津液辨证》','2026-05-10 14:42:25',1),(24,'QJ03','阴虚证','气血津液辨证','阴液不足，虚热内生所致的证候',NULL,'舌红少苔或无苔','脉细数','滋阴清热','《中医诊断学·气血津液辨证》','2026-05-10 14:42:25',1),(25,'QJ04','阳虚证','气血津液辨证','阳气不足，温煦功能减退所致的证候',NULL,'舌淡胖嫩，苔白滑','脉沉迟无力','温阳散寒','《中医诊断学·气血津液辨证》','2026-05-10 14:42:25',1),(26,'QJ05','气滞证','气血津液辨证','气机郁滞不通所致的证候',NULL,'舌淡红或暗红，苔薄白','脉弦','行气理气','《中医诊断学·气血津液辨证》','2026-05-10 14:42:25',1),(27,'QJ06','血瘀证','气血津液辨证','血液运行不畅，瘀滞于脏腑经络所致的证候',NULL,'舌质紫暗或有瘀点瘀斑，苔薄','脉涩或弦涩','活血化瘀','《中医诊断学·气血津液辨证》','2026-05-10 14:42:25',1),(28,'ZF01','心气虚证','脏腑辨证·心','心气不足，鼓动无力所致的证候',NULL,'舌淡胖，苔薄白','脉虚弱或结代','补益心气','《中医诊断学·脏腑辨证》','2026-05-10 14:42:25',1),(29,'ZF02','心火亢盛证','脏腑辨证·心','心火炽盛，扰乱心神所致的证候',NULL,'舌尖红绛，苔黄燥','脉数有力','清心泻火','《中医诊断学·脏腑辨证》','2026-05-10 14:42:25',1),(30,'ZF03','肝郁气滞证','脏腑辨证·肝','肝失疏泄，气机郁滞所致的证候',NULL,'舌淡红或暗红，苔薄白','脉弦','疏肝理气解郁','《中医诊断学·脏腑辨证》','2026-05-10 14:42:25',1),(31,'ZF04','肝火上炎证','脏腑辨证·肝','肝火炽盛，上冲头目所致的证候',NULL,'舌红绛，苔黄燥','脉弦数有力','清肝泻火','《中医诊断学·脏腑辨证》','2026-05-10 14:42:25',1),(32,'ZF05','脾虚湿盛证','脏腑辨证·脾','脾气虚弱，运化失职，水湿内停所致的证候',NULL,'舌淡胖大有齿痕，苔白腻或白滑','脉濡缓或细弱','健脾祛湿','《中医诊断学·脏腑辨证》','2026-05-10 14:42:25',1),(33,'ZF06','脾胃湿热证','脏腑辨证·脾','湿热内蕴脾胃所致的证候',NULL,'舌红，苔黄腻','脉滑数','清热化湿','《中医诊断学·脏腑辨证》','2026-05-10 14:42:25',1),(34,'ZF07','肺气虚证','脏腑辨证·肺','肺气不足，宣降功能减退所致的证候',NULL,'舌淡苔白','脉虚弱','补益肺气','《中医诊断学·脏腑辨证》','2026-05-10 14:42:25',1),(35,'ZF08','肺热壅盛证','脏腑辨证·肺','热邪壅肺，肺失宣降所致的证候',NULL,'舌红苔黄燥','脉滑数有力','清热泻肺','《中医诊断学·脏腑辨证》','2026-05-10 14:42:25',1),(36,'ZF09','肾阴虚证','脏腑辨证·肾','肾阴亏虚，失于濡养所致的证候',NULL,'舌红少苔或无苔','脉细数','滋补肾阴','《中医诊断学·脏腑辨证》','2026-05-10 14:42:25',1),(37,'ZF10','肾阳虚证','脏腑辨证·肾','肾阳不足，温煦功能减退所致的证候',NULL,'舌淡胖嫩，苔白滑','脉沉迟无力，尺部尤甚','温补肾阳','《中医诊断学·脏腑辨证》','2026-05-10 14:42:25',1),(38,'ZF11','心脾两虚证','脏腑辨证·兼证','心血不足、脾气虚弱所致的证候',NULL,'舌淡嫩，苔薄白','脉细弱','补益心脾、养血安神','《中医诊断学·脏腑辨证》','2026-05-10 14:42:25',1);
/*!40000 ALTER TABLE `syndrome_types` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `system_diagnosis`
--

DROP TABLE IF EXISTS `system_diagnosis`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `system_diagnosis` (
  `diagnosis_id` int(11) NOT NULL AUTO_INCREMENT,
  `record_id` int(11) NOT NULL COMMENT '每个病历对应一个系统诊断',
  `fusion_method` varchar(50) NOT NULL COMMENT '融合方法，如特征拼接+注意力',
  `model_version` varchar(20) NOT NULL DEFAULT '1.0' COMMENT '模型版本',
  `diagnosis_time` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `diagnosis_duration` float DEFAULT NULL COMMENT '诊断耗时(秒)',
  `confidence_score` float DEFAULT NULL COMMENT '总体置信度',
  `diagnosis_status` enum('待处理','处理中','已完成','失败') DEFAULT '待处理',
  `error_message` text COMMENT '错误信息',
  PRIMARY KEY (`diagnosis_id`),
  UNIQUE KEY `record_id` (`record_id`),
  KEY `idx_record_diagnosis` (`record_id`),
  KEY `idx_diagnosis_time` (`diagnosis_time`),
  CONSTRAINT `system_diagnosis_ibfk_1` FOREIGN KEY (`record_id`) REFERENCES `medical_records` (`record_id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `system_diagnosis`
--

LOCK TABLES `system_diagnosis` WRITE;
/*!40000 ALTER TABLE `system_diagnosis` DISABLE KEYS */;
/*!40000 ALTER TABLE `system_diagnosis` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `system_evaluation`
--

DROP TABLE IF EXISTS `system_evaluation`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `system_evaluation` (
  `evaluation_id` int(11) NOT NULL AUTO_INCREMENT,
  `evaluation_date` date NOT NULL,
  `total_cases` int(11) DEFAULT '0' COMMENT '总病例数',
  `processed_cases` int(11) DEFAULT '0' COMMENT '已处理病例数',
  `avg_confidence` float DEFAULT NULL COMMENT '平均置信度',
  `avg_processing_time` float DEFAULT NULL COMMENT '平均处理时间',
  `doctor_agreement_rate` float DEFAULT NULL COMMENT '医生同意率',
  `common_syndrome_distribution` json DEFAULT NULL COMMENT '常见证型分布',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`evaluation_id`),
  UNIQUE KEY `uk_evaluation_date` (`evaluation_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `system_evaluation`
--

LOCK TABLES `system_evaluation` WRITE;
/*!40000 ALTER TABLE `system_evaluation` DISABLE KEYS */;
/*!40000 ALTER TABLE `system_evaluation` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `system_logs`
--

DROP TABLE IF EXISTS `system_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `system_logs` (
  `log_id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) DEFAULT NULL COMMENT '操作用户，NULL表示系统操作',
  `log_type` enum('用户登录','数据采集','辨证分析','系统配置','错误') NOT NULL,
  `action` varchar(100) NOT NULL,
  `details` json DEFAULT NULL COMMENT '详细信息',
  `ip_address` varchar(45) DEFAULT NULL,
  `user_agent` text,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`log_id`),
  KEY `idx_log_type_time` (`log_type`,`created_at`),
  KEY `idx_user_time` (`user_id`,`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `system_logs`
--

LOCK TABLES `system_logs` WRITE;
/*!40000 ALTER TABLE `system_logs` DISABLE KEYS */;
/*!40000 ALTER TABLE `system_logs` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `text_features`
--

DROP TABLE IF EXISTS `text_features`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `text_features` (
  `feature_id` int(11) NOT NULL AUTO_INCREMENT,
  `data_id` int(11) NOT NULL COMMENT '对应的文本数据',
  `record_id` int(11) NOT NULL COMMENT '所属病历',
  `feature_type` enum('BERT向量','TF-IDF向量','关键词','其他') NOT NULL,
  `feature_data` json NOT NULL COMMENT '特征数据，存储向量或结构化特征',
  `extraction_method` varchar(100) DEFAULT NULL COMMENT '特征提取方法',
  `extraction_time` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `feature_dimension` int(11) DEFAULT NULL COMMENT '特征维度',
  `feature_version` varchar(20) DEFAULT '1.0' COMMENT '特征版本',
  PRIMARY KEY (`feature_id`),
  KEY `data_id` (`data_id`),
  KEY `idx_record_features` (`record_id`,`feature_type`),
  KEY `idx_feature_version` (`feature_version`),
  CONSTRAINT `text_features_ibfk_1` FOREIGN KEY (`data_id`) REFERENCES `multimodal_data` (`data_id`) ON DELETE CASCADE,
  CONSTRAINT `text_features_ibfk_2` FOREIGN KEY (`record_id`) REFERENCES `medical_records` (`record_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `text_features`
--

LOCK TABLES `text_features` WRITE;
/*!40000 ALTER TABLE `text_features` DISABLE KEYS */;
/*!40000 ALTER TABLE `text_features` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `users` (
  `user_id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `real_name` varchar(50) NOT NULL,
  `user_type` enum('医生','系统管理员','研究员') NOT NULL DEFAULT '医生',
  `title` varchar(50) DEFAULT NULL COMMENT '职称',
  `hospital` varchar(100) DEFAULT NULL COMMENT '所属医院/机构',
  `email` varchar(100) DEFAULT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `last_login` timestamp NULL DEFAULT NULL,
  `is_active` tinyint(1) DEFAULT '1',
  PRIMARY KEY (`user_id`),
  UNIQUE KEY `username` (`username`),
  KEY `idx_username` (`username`),
  KEY `idx_user_type` (`user_type`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping events for database 'demosql'
--

--
-- Dumping routines for database 'demosql'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-07-06 19:09:25
