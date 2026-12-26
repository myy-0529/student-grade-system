-- ============================================================
-- 学生成绩管理系统 数据库初始化脚本
-- 项目：Python Flask + MySQL + HTML 简易网页系统
-- 使用：在 MySQL 命令行或客户端中直接执行本文件即可
--       mysql -u root -p < sql/init.sql
-- ============================================================

-- 1. 创建数据库（若已存在则跳过）
CREATE DATABASE IF NOT EXISTS student_grades DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE student_grades;

-- 2. 学生表
CREATE TABLE IF NOT EXISTS students (
    student_id INT PRIMARY KEY COMMENT '学号',
    name       VARCHAR(50)  NOT NULL COMMENT '姓名',
    gender     VARCHAR(10)  COMMENT '性别',
    major      VARCHAR(50)  COMMENT '专业',
    class_name VARCHAR(50)  COMMENT '班级'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='学生表';

-- 3. 课程表
CREATE TABLE IF NOT EXISTS courses (
    course_id   INT PRIMARY KEY AUTO_INCREMENT COMMENT '课程编号',
    course_name VARCHAR(100) NOT NULL COMMENT '课程名称',
    credit      INT          COMMENT '学分',
    teacher     VARCHAR(50)  COMMENT '任课教师'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='课程表';

-- 4. 成绩表（外键关联学生表与课程表）
CREATE TABLE IF NOT EXISTS scores (
    id         INT PRIMARY KEY AUTO_INCREMENT COMMENT '记录编号',
    student_id INT NOT NULL COMMENT '学号',
    course_id  INT NOT NULL COMMENT '课程编号',
    score      DECIMAL(5,2) COMMENT '成绩',
    CONSTRAINT fk_scores_student FOREIGN KEY (student_id) REFERENCES students(student_id),
    CONSTRAINT fk_scores_course  FOREIGN KEY (course_id)  REFERENCES courses(course_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='成绩表';

-- ============================================================
-- 5. 初始化示例数据
-- ============================================================

-- 学生（10 名，覆盖 3 个专业）
INSERT INTO students (student_id, name, gender, major, class_name) VALUES
(20230101, '张伟',   '男', '金融学',     '金工2301'),
(20230102, '王芳',   '女', '金融学',     '金工2301'),
(20230103, '李娜',   '女', '金融科技',   '金融科技2301'),
(20230104, '刘洋',   '男', '金融科技',   '金融科技2301'),
(20230105, '陈静',   '女', '信息与计算科学', '信计2301'),
(20230106, '杨帆',   '男', '信息与计算科学', '信计2301'),
(20230107, '赵磊',   '男', '金融学',     '金工2302'),
(20230108, '孙悦',   '女', '金融科技',   '金融科技2301'),
(20230109, '周涛',   '男', '信息与计算科学', '信计2302'),
(20230110, '吴倩',   '女', '金融学',     '金工2302');

-- 课程（5 门）
INSERT INTO courses (course_name, credit, teacher) VALUES
('高等数学',   5, '王建国'),
('概率论与数理统计', 3, '李秀英'),
('Python 程序设计', 3, '张明'),
('数据库原理', 3, '刘志强'),
('金融学导论', 2, '陈红');

-- 成绩（覆盖高/中/低分，含不及格样例）
INSERT INTO scores (student_id, course_id, score) VALUES
(20230101, 1, 88.5), (20230101, 2, 92.0), (20230101, 3, 79.5),
(20230102, 1, 95.0), (20230102, 3, 91.5),
(20230103, 2, 85.0), (20230103, 4, 90.5), (20230103, 5, 78.0),
(20230104, 1, 55.5), (20230104, 3, 68.0), (20230104, 4, 72.0),
(20230105, 1, 93.5), (20230105, 2, 96.0), (20230105, 4, 89.0),
(20230106, 2, 82.5), (20230106, 3, 77.0),
(20230107, 1, 64.0), (20230107, 5, 58.5),
(20230108, 2, 90.0), (20230108, 4, 93.5), (20230108, 5, 87.0),
(20230109, 1, 74.5), (20230109, 3, 52.0),
(20230110, 1, 86.0), (20230110, 5, 91.0);
