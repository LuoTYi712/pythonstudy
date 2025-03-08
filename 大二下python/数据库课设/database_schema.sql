-- 创建医院门诊预约系统数据库
CREATE DATABASE IF NOT EXISTS hospital_appointment CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE hospital_appointment;

-- 删除已有的表（如果存在），防止重复创建
DROP TABLE IF EXISTS MedicalRecordMedications;
DROP TABLE IF EXISTS AppointmentReminders;
DROP TABLE IF EXISTS MedicalRecords;
DROP TABLE IF EXISTS Appointments;
DROP TABLE IF EXISTS Schedules;
DROP TABLE IF EXISTS DoctorWorkingHours;
DROP TABLE IF EXISTS DepartmentWorkingHours;
DROP TABLE IF EXISTS Medications;
DROP TABLE IF EXISTS Patients;
DROP TABLE IF EXISTS Doctors;
DROP TABLE IF EXISTS Departments;
DROP TABLE IF EXISTS Users;
DROP TABLE IF EXISTS HospitalSettings;

-- 用户表（基表）
CREATE TABLE Users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(100) NOT NULL,
    role ENUM('patient', 'doctor', 'admin') NOT NULL,
    name VARCHAR(50) NOT NULL,
    gender ENUM('M', 'F', 'O') NOT NULL,
    birth_date DATE,
    contact_phone VARCHAR(20),
    email VARCHAR(50) UNIQUE,
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login_time TIMESTAMP NULL,
    is_active BOOLEAN DEFAULT TRUE,
    INDEX idx_username (username),
    INDEX idx_role (role)
);

-- 科室表
CREATE TABLE Departments (
    department_id INT PRIMARY KEY AUTO_INCREMENT,
    department_name VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    parent_department_id INT NULL,
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (parent_department_id) REFERENCES Departments(department_id) ON DELETE SET NULL,
    INDEX idx_department_name (department_name)
);

-- 医生表（继承用户）
CREATE TABLE Doctors (
    doctor_id INT PRIMARY KEY,
    department_id INT NOT NULL,
    title VARCHAR(50),
    introduction TEXT,
    education TEXT,
    expertise TEXT,
    work_experience TEXT,
    consultation_fee DECIMAL(10, 2) DEFAULT 0.00,
    is_accepting_patients BOOLEAN DEFAULT TRUE,
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (doctor_id) REFERENCES Users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (department_id) REFERENCES Departments(department_id) ON DELETE CASCADE,
    INDEX idx_department_id (department_id),
    INDEX idx_is_accepting_patients (is_accepting_patients)
);

-- 患者表（继承用户）
CREATE TABLE Patients (
    patient_id INT PRIMARY KEY,
    medical_history TEXT,
    allergies TEXT,
    insurance_info TEXT,
    emergency_contact_name VARCHAR(50),
    emergency_contact_phone VARCHAR(20),
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES Users(user_id) ON DELETE CASCADE
);

-- 排班表
CREATE TABLE Schedules (
    schedule_id INT PRIMARY KEY AUTO_INCREMENT,
    doctor_id INT NOT NULL,
    department_id INT NOT NULL,
    schedule_date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    available_slots INT NOT NULL,
    total_slots INT NOT NULL,
    status ENUM('available', 'full', 'cancelled', 'modified') DEFAULT 'available',
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (doctor_id) REFERENCES Doctors(doctor_id) ON DELETE CASCADE,
    FOREIGN KEY (department_id) REFERENCES Departments(department_id) ON DELETE CASCADE,
    UNIQUE KEY unique_schedule (doctor_id, schedule_date, start_time),
    INDEX idx_schedule_date (schedule_date),
    INDEX idx_department_id (department_id),
    INDEX idx_doctor_id (doctor_id),
    INDEX idx_status (status)
);

-- 预约表
CREATE TABLE Appointments (
    appointment_id INT PRIMARY KEY AUTO_INCREMENT,
    patient_id INT NOT NULL,
    schedule_id INT NOT NULL,
    appointment_time DATETIME NOT NULL,
    status ENUM('pending', 'confirmed', 'completed', 'cancelled', 'no_show', 'rescheduled') DEFAULT 'pending',
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    cancellation_reason TEXT,
    notes TEXT,
    FOREIGN KEY (patient_id) REFERENCES Patients(patient_id) ON DELETE CASCADE,
    FOREIGN KEY (schedule_id) REFERENCES Schedules(schedule_id) ON DELETE CASCADE,
    UNIQUE KEY unique_patient_schedule (patient_id, schedule_id, status),
    INDEX idx_patient_id (patient_id),
    INDEX idx_schedule_id (schedule_id),
    INDEX idx_status (status),
    INDEX idx_appointment_time (appointment_time)
);

-- 病历表
CREATE TABLE MedicalRecords (
    record_id INT PRIMARY KEY AUTO_INCREMENT,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    appointment_id INT UNIQUE,
    diagnosis TEXT,
    treatment_plan TEXT,
    prescription TEXT,
    symptoms TEXT,
    examination_results TEXT,
    follow_up_date DATE,
    record_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES Patients(patient_id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES Doctors(doctor_id) ON DELETE CASCADE,
    FOREIGN KEY (appointment_id) REFERENCES Appointments(appointment_id) ON DELETE SET NULL,
    INDEX idx_patient_id (patient_id),
    INDEX idx_doctor_id (doctor_id),
    INDEX idx_record_time (record_time)
);

-- 医生工作时间配置表
CREATE TABLE DoctorWorkingHours (
    working_hours_id INT PRIMARY KEY AUTO_INCREMENT,
    doctor_id INT NOT NULL,
    day_of_week ENUM('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday') NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (doctor_id) REFERENCES Doctors(doctor_id) ON DELETE CASCADE,
    UNIQUE KEY unique_doctor_day (doctor_id, day_of_week)
);

-- 科室工作时间配置表
CREATE TABLE DepartmentWorkingHours (
    working_hours_id INT PRIMARY KEY AUTO_INCREMENT,
    department_id INT NOT NULL,
    day_of_week ENUM('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday') NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES Departments(department_id) ON DELETE CASCADE,
    UNIQUE KEY unique_department_day (department_id, day_of_week)
);

-- 药品表
CREATE TABLE Medications (
    medication_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    dosage_form ENUM('tablet', 'capsule', 'liquid', 'injection', 'cream', 'ointment', 'other') NOT NULL,
    dosage_strength VARCHAR(50),
    contraindications TEXT,
    precautions TEXT,
    storage_conditions TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_medication_name (name)
);

-- 病历药品关联表（多对多关系）
CREATE TABLE MedicalRecordMedications (
    record_id INT NOT NULL,
    medication_id INT NOT NULL,
    dosage VARCHAR(50),
    frequency VARCHAR(50),
    duration VARCHAR(50),
    instructions TEXT,
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (record_id, medication_id),
    FOREIGN KEY (record_id) REFERENCES MedicalRecords(record_id) ON DELETE CASCADE,
    FOREIGN KEY (medication_id) REFERENCES Medications(medication_id) ON DELETE CASCADE
);

-- 预约提醒记录表
CREATE TABLE AppointmentReminders (
    reminder_id INT PRIMARY KEY AUTO_INCREMENT,
    appointment_id INT NOT NULL,
    reminder_type ENUM('sms', 'email', 'push_notification') NOT NULL,
    reminder_time DATETIME NOT NULL,
    is_sent BOOLEAN DEFAULT FALSE,
    sent_time DATETIME NULL,
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (appointment_id) REFERENCES Appointments(appointment_id) ON DELETE CASCADE,
    INDEX idx_appointment_id (appointment_id),
    INDEX idx_reminder_time (reminder_time),
    INDEX idx_is_sent (is_sent)
);

-- 医院配置表
CREATE TABLE HospitalSettings (
    setting_id INT PRIMARY KEY AUTO_INCREMENT,
    setting_name VARCHAR(100) UNIQUE NOT NULL,
    setting_value TEXT,
    setting_type ENUM('string', 'integer', 'boolean', 'date', 'time', 'datetime', 'text') NOT NULL,
    description TEXT,
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 插入医院基本配置
INSERT INTO HospitalSettings (setting_name, setting_value, setting_type, description) VALUES
('hospital_name', '健康医院', 'string', '医院名称'),
('hospital_address', '北京市海淀区健康路123号', 'string', '医院地址'),
('hospital_phone', '010-12345678', 'string', '医院联系电话'),
('hospital_email', 'info@healthhospital.com', 'string', '医院电子邮箱'),
('appointment_slot_duration', '30', 'integer', '预约时段时长（分钟）'),
('max_appointments_per_day', '20', 'integer', '每位医生每天最多预约数'),
('reminder_time_before', '24', 'integer', '预约提醒提前时间（小时）'),
('allow_online_booking', 'true', 'boolean', '是否允许在线预约'),
('working_days', 'Monday,Tuesday,Wednesday,Thursday,Friday', 'string', '医院工作日'),
('emergency_phone', '120', 'string', '医院急诊电话');

-- 插入示例科室数据
INSERT INTO Departments (department_name, description) VALUES
('内科', '诊断和治疗各种内科疾病，包括心血管、消化、呼吸等系统疾病'),
('外科', '手术和外科疾病治疗，包括普外科、骨科、神经外科等'),
('儿科', '专门针对儿童的医疗服务，涵盖儿童保健和疾病治疗'),
('妇产科', '妇女疾病和妊娠相关问题的诊断和治疗'),
('眼科', '眼部疾病诊断、治疗和视力矫正'),
('口腔科', '口腔疾病预防、诊断和治疗，包括牙齿和颌面部疾病'),
('皮肤科', '皮肤疾病诊断和治疗，包括美容皮肤科'),
('神经内科', '神经系统疾病的诊断和治疗，如头痛、癫痫、中风等'),
('心理科', '心理健康评估、心理咨询和心理治疗服务'),
('康复科', '疾病或创伤后的功能恢复和康复治疗');

-- 创建管理员账户（密码已修改为 123456）
INSERT INTO Users (username, password_hash, role, name, gender, contact_phone, email, create_time)
VALUES ('admin', SHA2('123456', 256), 'admin', '系统管理员', 'M', '13800000000', 'admin@hospital.com', NOW());

-- 创建示例医生账户（密码已修改为 123456）
INSERT INTO Users (username, password_hash, role, name, gender, birth_date, contact_phone, email, create_time) VALUES
('doctor1', SHA2('123456', 256), 'doctor', '张医生', 'M', '1975-05-10', '13900000001', 'zhang@hospital.com', NOW()),
('doctor2', SHA2('123456', 256), 'doctor', '李医生', 'F', '1980-08-15', '13900000002', 'li@hospital.com', NOW()),
('doctor3', SHA2('123456', 256), 'doctor', '王医生', 'M', '1978-03-20', '13900000003', 'wang@hospital.com', NOW()),
('doctor4', SHA2('123456', 256), 'doctor', '赵医生', 'F', '1985-11-05', '13900000004', 'zhao@hospital.com', NOW()),
('doctor5', SHA2('123456', 256), 'doctor', '刘医生', 'M', '1977-07-12', '13900000005', 'liu@hospital.com', NOW());

-- 关联医生到科室
INSERT INTO Doctors (doctor_id, department_id, title, introduction, education, expertise, consultation_fee) VALUES
(2, 1, '主任医师', '心血管疾病专家，拥有20年临床经验', '北京医科大学医学博士', '冠心病、高血压、心力衰竭', 200.00),
(3, 2, '副主任医师', '擅长普外科手术，特别是胃肠手术', '上海医科大学医学硕士', '胃肠肿瘤、疝气、阑尾炎', 180.00),
(4, 3, '主治医师', '儿科常见病及疑难病诊治', '首都医科大学医学学士', '儿童呼吸、消化疾病', 150.00),
(5, 4, '主任医师', '妇产科专家，擅长妇科肿瘤和产科', '协和医科大学医学博士', '妇科肿瘤、高危妊娠', 220.00),
(6, 5, '副主任医师', '眼科常见病及疑难病诊治，擅长白内障手术', '中山大学中山眼科中心博士', '白内障、青光眼、视网膜疾病', 200.00);

-- 创建示例患者账户（密码已修改为 123456）
INSERT INTO Users (username, password_hash, role, name, gender, birth_date, contact_phone, email, create_time) VALUES
('patient1', SHA2('123456', 256), 'patient', '张三', 'M', '1990-01-15', '13700000001', 'zhangsan@example.com', NOW()),
('patient2', SHA2('123456', 256), 'patient', '李四', 'F', '1985-05-20', '13700000002', 'lisi@example.com', NOW()),
('patient3', SHA2('123456', 256), 'patient', '王五', 'M', '1978-10-10', '13700000003', 'wangwu@example.com', NOW()),
('patient4', SHA2('123456', 256), 'patient', '赵六', 'F', '1995-03-05', '13700000004', 'zhaoliu@example.com', NOW()),
('patient5', SHA2('123456', 256), 'patient', '钱七', 'M', '1982-07-25', '13700000005', 'qianqi@example.com', NOW());

-- 关联患者信息
INSERT INTO Patients (patient_id, medical_history, allergies) VALUES
(7, '高血压病史5年', '青霉素过敏'),
(8, '无重大疾病史', '无'),
(9, '糖尿病病史3年', '花粉过敏'),
(10, '哮喘病史10年', '海鲜过敏'),
(11, '无重大疾病史', '无');

-- 为医生设置工作时间
INSERT INTO DoctorWorkingHours (doctor_id, day_of_week, start_time, end_time) VALUES
(2, 'Monday', '08:30:00', '17:30:00'),
(2, 'Tuesday', '08:30:00', '17:30:00'),
(2, 'Wednesday', '08:30:00', '17:30:00'),
(3, 'Monday', '09:00:00', '18:00:00'),
(3, 'Wednesday', '09:00:00', '18:00:00'),
(3, 'Friday', '09:00:00', '18:00:00'),
(4, 'Tuesday', '08:00:00', '16:00:00'),
(4, 'Thursday', '08:00:00', '16:00:00'),
(4, 'Saturday', '09:00:00', '12:00:00'),
(5, 'Monday', '13:30:00', '20:30:00'),
(5, 'Tuesday', '13:30:00', '20:30:00'),
(5, 'Thursday', '13:30:00', '20:30:00'),
(5, 'Friday', '13:30:00', '20:30:00'),
(6, 'Monday', '08:30:00', '17:30:00'),
(6, 'Wednesday', '08:30:00', '17:30:00'),
(6, 'Friday', '08:30:00', '17:30:00'),
(6, 'Saturday', '09:00:00', '12:00:00');

-- 创建示例排班（下周的排班）
INSERT INTO Schedules (doctor_id, department_id, schedule_date, start_time, end_time, available_slots, total_slots, create_time)
SELECT
    doctor_id,
    department_id,
    DATE_ADD(CURDATE(), INTERVAL 1 DAY + (t.n * 7)) AS schedule_date,
    '09:00:00' AS start_time,
    '17:00:00' AS end_time,
    16 AS available_slots,  -- 8小时，每30分钟一个时段
    16 AS total_slots,
    NOW() AS create_time
FROM Doctors
CROSS JOIN (SELECT 0 AS n UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4) t
WHERE EXISTS (
    SELECT 1 FROM DoctorWorkingHours
    WHERE doctor_id = Doctors.doctor_id
    AND day_of_week = CASE
        WHEN DAYNAME(DATE_ADD(CURDATE(), INTERVAL 1 DAY + (t.n * 7))) = 'Monday' THEN 'Monday'
        WHEN DAYNAME(DATE_ADD(CURDATE(), INTERVAL 1 DAY + (t.n * 7))) = 'Tuesday' THEN 'Tuesday'
        WHEN DAYNAME(DATE_ADD(CURDATE(), INTERVAL 1 DAY + (t.n * 7))) = 'Wednesday' THEN 'Wednesday'
        WHEN DAYNAME(DATE_ADD(CURDATE(), INTERVAL 1 DAY + (t.n * 7))) = 'Thursday' THEN 'Thursday'
        WHEN DAYNAME(DATE_ADD(CURDATE(), INTERVAL 1 DAY + (t.n * 7))) = 'Friday' THEN 'Friday'
        WHEN DAYNAME(DATE_ADD(CURDATE(), INTERVAL 1 DAY + (t.n * 7))) = 'Saturday' THEN 'Saturday'
        ELSE NULL
    END
);

-- 创建示例预约
INSERT INTO Appointments (patient_id, schedule_id, appointment_time, status, create_time) VALUES
(7, 1, '2025-07-02 09:30:00', 'confirmed', NOW() - INTERVAL 1 DAY),
(8, 1, '2025-07-02 10:00:00', 'confirmed', NOW() - INTERVAL 1 DAY),
(9, 2, '2025-07-03 14:30:00', 'completed', NOW() - INTERVAL 3 DAY),
(7, 3, '2025-07-04 10:30:00', 'confirmed', NOW() - INTERVAL 2 DAY),
(10, 4, '2025-07-05 11:00:00', 'pending', NOW()),
(11, 5, '2025-07-08 09:30:00', 'confirmed', NOW() - INTERVAL 1 DAY);

-- 更新对应排班的可用名额
UPDATE Schedules s
JOIN (
    SELECT schedule_id, COUNT(*) AS booked_slots
    FROM Appointments
    WHERE status IN ('pending', 'confirmed')
    GROUP BY schedule_id
) a ON s.schedule_id = a.schedule_id
SET s.available_slots = s.total_slots - a.booked_slots,
    s.status = CASE
        WHEN s.total_slots - a.booked_slots = 0 THEN 'full'
        ELSE 'available'
    END;

-- 创建示例药品数据
INSERT INTO Medications (name, description, dosage_form, dosage_strength, contraindications, precautions) VALUES
('阿司匹林', '非甾体抗炎药，用于解热、镇痛、抗炎', 'tablet', '100mg', '对阿司匹林过敏者禁用，有出血倾向者慎用', '长期使用可能导致胃肠道出血'),
('布洛芬', '非甾体抗炎药，用于缓解轻至中度疼痛', 'tablet', '200mg', '孕妇及哺乳期妇女禁用', '可能引起胃肠道不适'),
('阿莫西林', '抗生素，用于治疗细菌感染', 'capsule', '500mg', '对青霉素类药物过敏者禁用', '服药期间避免饮酒'),
('奥美拉唑', '质子泵抑制剂，用于治疗胃酸过多', 'capsule', '20mg', '严重肾功能不全者慎用', '长期使用可能导致维生素B12缺乏'),
('氯雷他定', '抗组胺药，用于缓解过敏症状', 'tablet', '10mg', '对本品过敏者禁用', '服药后可能出现嗜睡');

-- 创建示例病历（确保预约状态为completed）
UPDATE Appointments SET status = 'completed' WHERE appointment_id = 3;

-- 确保病历已自动创建
SELECT @record_id := record_id FROM MedicalRecords WHERE appointment_id = 3;

-- 关联病历和药品（仅在病历存在时执行）
INSERT INTO MedicalRecordMedications (record_id, medication_id, dosage, frequency, duration)
SELECT @record_id, 1, '100mg', '每天一次', '长期'
WHERE @record_id IS NOT NULL;

INSERT INTO MedicalRecordMedications (record_id, medication_id, dosage, frequency, duration)
SELECT @record_id, 4, '5mg', '每天一次', '长期'
WHERE @record_id IS NOT NULL;

-- 存储过程：预约流程
DELIMITER $$

CREATE PROCEDURE BookAppointment(
    IN p_patient_id INT,
    IN p_schedule_id INT,
    IN p_appointment_time DATETIME,
    OUT success BOOLEAN,
    OUT message VARCHAR(255)
)
BEGIN
    DECLARE appointment_count INT;
    DECLARE slot_available INT;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET success = FALSE;
        SET message = '预约失败：数据库错误';
    END;

    START TRANSACTION;

    -- 检查排班是否存在且可预约
    SELECT available_slots INTO slot_available
    FROM Schedules
    WHERE schedule_id = p_schedule_id
    AND available_slots > 0
    AND status = 'available'
    AND schedule_date = DATE(p_appointment_time);

    IF slot_available IS NULL THEN
        SET success = FALSE;
        SET message = '预约失败：该时段不可预约';
        RETURN;
    END IF;

    -- 检查患者是否已有该时段的预约
    SELECT COUNT(*) INTO appointment_count
    FROM Appointments
    WHERE patient_id = p_patient_id
    AND schedule_id = p_schedule_id
    AND status IN ('pending', 'confirmed');

    IF appointment_count > 0 THEN
        SET success = FALSE;
        SET message = '预约失败：您已有该时段的预约';
        RETURN;
    END IF;

    -- 检查预约时间是否在排班时间范围内
    IF NOT EXISTS (
        SELECT 1 FROM Schedules
        WHERE schedule_id = p_schedule_id
        AND TIME(p_appointment_time) >= start_time
        AND TIME(p_appointment_time) < end_time
    ) THEN
        SET success = FALSE;
        SET message = '预约失败：选择的时间不在医生排班范围内';
        RETURN;
    END IF;

    -- 检查是否与现有预约冲突
    SELECT COUNT(*) INTO appointment_count
    FROM Appointments a
    JOIN Schedules s ON a.schedule_id = s.schedule_id
    WHERE s.doctor_id = (SELECT doctor_id FROM Schedules WHERE schedule_id = p_schedule_id)
    AND a.appointment_time = p_appointment_time
    AND a.status IN ('pending', 'confirmed');

    IF appointment_count > 0 THEN
        SET success = FALSE;
        SET message = '预约失败：该时段已被其他患者预约';
        RETURN;
    END IF;

    -- 创建预约记录
    INSERT INTO Appointments (patient_id, schedule_id, appointment_time, status)
    VALUES (p_patient_id, p_schedule_id, p_appointment_time, 'confirmed');

    -- 创建预约提醒
    INSERT INTO AppointmentReminders (appointment_id, reminder_type, reminder_time)
    VALUES (LAST_INSERT_ID(), 'sms', p_appointment_time - INTERVAL 24 HOUR);

    -- 更新排班可用名额
    UPDATE Schedules
    SET available_slots = available_slots - 1
    WHERE schedule_id = p_schedule_id;

    -- 检查是否已满
    IF (SELECT available_slots FROM Schedules WHERE schedule_id = p_schedule_id) = 0 THEN
        UPDATE Schedules
        SET status = 'full'
        WHERE schedule_id = p_schedule_id;
    END IF;

    SET success = TRUE;
    SET message = '预约成功';
    COMMIT;
END$$

DELIMITER ;

-- 存储过程：取消预约
DELIMITER $$

CREATE PROCEDURE CancelAppointment(
    IN p_appointment_id INT,
    IN p_reason TEXT,
    OUT success BOOLEAN,
    OUT message VARCHAR(255)
)
BEGIN
    DECLARE v_schedule_id INT;
    DECLARE appointment_status VARCHAR(50);

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET success = FALSE;
        SET message = '取消预约失败：数据库错误';
    END;

    START TRANSACTION;

    -- 获取预约的排班ID和状态
    SELECT schedule_id, status INTO v_schedule_id, appointment_status
    FROM Appointments
    WHERE appointment_id = p_appointment_id;

    -- 检查预约是否存在且可取消
    IF v_schedule_id IS NULL THEN
        SET success = FALSE;
        SET message = '取消失败：预约不存在';
        RETURN;
    END IF;

    IF appointment_status NOT IN ('pending', 'confirmed') THEN
        SET success = FALSE;
        SET message = '取消失败：预约状态不允许取消';
        RETURN;
    END IF;

    -- 更新预约状态
    UPDATE Appointments
    SET status = 'cancelled',
        cancellation_reason = p_reason
    WHERE appointment_id = p_appointment_id;

    -- 更新排班可用名额
    UPDATE Schedules
    SET available_slots = available_slots + 1,
        status = CASE
            WHEN available_slots + 1 > 0 THEN 'available'
            ELSE status
        END
    WHERE schedule_id = v_schedule_id;

    -- 更新预约提醒状态
    UPDATE AppointmentReminders
    SET is_sent = TRUE,
        sent_time = NOW()
    WHERE appointment_id = p_appointment_id;

    COMMIT;
    SET success = TRUE;
    SET message = '预约已成功取消';
END$$

DELIMITER ;

-- 触发器：自动创建病历
DELIMITER $$

DROP TRIGGER IF EXISTS after_appointment_complete$$

CREATE TRIGGER after_appointment_complete
AFTER UPDATE ON Appointments
FOR EACH ROW
BEGIN
    IF OLD.status != 'completed' AND NEW.status = 'completed' THEN
        INSERT INTO MedicalRecords (patient_id, doctor_id, appointment_id)
        SELECT
            a.patient_id,
            s.doctor_id,
            a.appointment_id
        FROM Appointments a
        JOIN Schedules s ON a.schedule_id = s.schedule_id
        WHERE a.appointment_id = NEW.appointment_id;
    END IF;
END$$

DELIMITER ;

-- 视图：医生出诊统计
CREATE OR REPLACE VIEW DoctorScheduleStats AS
SELECT
    d.doctor_id,
    u.name AS doctor_name,
    dept.department_name,
    COUNT(s.schedule_id) AS total_schedules,
    SUM(s.total_slots) AS total_slots,
    SUM(s.total_slots - s.available_slots) AS booked_slots,
    ROUND(SUM(s.total_slots - s.available_slots) / NULLIF(SUM(s.total_slots), 0) * 100, 2) AS booking_rate,
    MAX(s.schedule_date) AS last_schedule_date
FROM Doctors d
JOIN Users u ON d.doctor_id = u.user_id
JOIN Departments dept ON d.department_id = dept.department_id
LEFT JOIN Schedules s ON d.doctor_id = s.doctor_id
GROUP BY d.doctor_id, dept.department_name, u.name;

-- 视图：患者预约历史
CREATE OR REPLACE VIEW PatientAppointmentHistory AS
SELECT
    a.appointment_id,
    p.patient_id,
    u.name AS patient_name,
    s.schedule_id,
    d.doctor_id,
    u2.name AS doctor_name,
    dept.department_name,
    a.appointment_time,
    a.status,
    a.create_time,
    a.update_time,
    mr.record_id
FROM Appointments a
JOIN Patients p ON a.patient_id = p.patient_id
JOIN Users u ON p.patient_id = u.user_id
JOIN Schedules s ON a.schedule_id = s.schedule_id
JOIN Doctors d ON s.doctor_id = d.doctor_id
JOIN Users u2 ON d.doctor_id = u2.user_id
JOIN Departments dept ON s.department_id = dept.department_id
LEFT JOIN MedicalRecords mr ON a.appointment_id = mr.appointment_id
ORDER BY a.appointment_time DESC;