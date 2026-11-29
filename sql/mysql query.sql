
CREATE DATABASE student_task_manager;

USE student_task_manager;

CREATE TABLE students
(
    std_id INT PRIMARY KEY AUTO_INCREMENT,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    gender VARCHAR(20),
    mob_no VARCHAR(50),
    email VARCHAR(50),
    course_name VARCHAR(100),
    admission_date DATE
);

INSERT INTO students
(
    first_name,
    last_name,
    gender,
    mob_no,
    email,
    course_name,
    admission_date
)
VALUES
(
    'samiksha',
    'Masarankar',
    'Female',
    '4348434474',
    'sammasarankar@gmail.com',
    'Python',
    CURDATE()
);

INSERT INTO students
(
    first_name,
    last_name,
    gender,
    mob_no,
    email,
    course_name,
    admission_date
)
VALUES
(
    'sairaj',
    'patil',
    'Male',
    '8287434474',
    'sairaj@gmail.com',
    'Python',
    CURDATE()
);



CREATE TABLE attendance
(
    attendance_id INT PRIMARY KEY AUTO_INCREMENT,
    std_id INT,
    attendance_date DATE,
    attendance_status VARCHAR(20),
    remark TEXT,

    FOREIGN KEY (std_id)
    REFERENCES students(std_id)
);

create table tasks
(
	task_id int auto_increment primary key,
    task_name varchar(100) not null,
    due_date date,
    maximum_marks int not null default 100,
    task_description text
    
);
 show tables;
 
 CREATE TABLE student_tasks
(
    student_task_id INT PRIMARY KEY AUTO_INCREMENT,
    std_id INT,
    task_id INT,
    marks_obtained INT,
    submission_date DATE,
    submission_status VARCHAR(50),
    remarks TEXT,

    FOREIGN KEY (std_id)
	REFERENCES students(std_id),

    FOREIGN KEY (task_id)
	REFERENCES tasks(task_id)
);