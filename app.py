
from flask import Flask, render_template, request, redirect, session
from db_config import get_database_connection

# Create Flask Application
app = Flask(__name__)

app.secret_key = 'student_task_manager'


# Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        # Create database connection
        connection = get_database_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT *
            FROM users
            WHERE username = %s AND password = %s
        """

        cursor.execute(query, (username, password))
        user = cursor.fetchone()

        cursor.close()
        connection.close()

        # Check if user is authenticated
        if user:

            session['user_id'] = user['user_id']
            session['full_name'] = user['full_name']

            return redirect('/')

        else:

            return render_template(
                'login.html',
                error='Invalid Username or Password'
            )

    return render_template(
        'login.html',
        error=None
    )


# Logout Route
@app.route('/logout')
def logout():

    session.clear()

    return redirect('/login')


# Home Page (Dashboard)
@app.route('/')
def home():

    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    # Total Students
    cursor.execute("SELECT COUNT(*) AS total FROM students")
    total_students = cursor.fetchone()['total']

    # Total Tasks
    cursor.execute("SELECT COUNT(*) AS total FROM tasks")
    total_tasks = cursor.fetchone()['total']

    # Total Attendance Records
    cursor.execute("SELECT COUNT(*) AS total FROM attendance")
    total_attendance = cursor.fetchone()['total']

    # Total Task Assignments
    cursor.execute("SELECT COUNT(*) AS total FROM student_tasks")
    total_assignments = cursor.fetchone()['total']

    cursor.close()
    connection.close()

    return render_template(
        'index.html',
        total_students=total_students,
        total_tasks=total_tasks,
        total_attendance=total_attendance,
        total_assignments=total_assignments
    )


# Add Student Page
@app.route('/add_student/', methods=['GET', 'POST'])
def add_student():

    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':

        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mob_no']
        email = request.form['email']
        course_name = request.form['course_name']

        query = """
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
            VALUES (%s, %s, %s, %s, %s, %s, CURDATE())
        """

        cursor.execute(query, (
            first_name,
            last_name,
            gender,
            mobile_number,
            email,
            course_name
        ))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect('/students')

    cursor.close()
    connection.close()

    return render_template('add_student.html')


# Students List Page
@app.route('/students')
def students():

    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT *
        FROM students
        ORDER BY std_id DESC
    """

    cursor.execute(query)
    student_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'students.html',
        students=student_list
    )


# Edit Student Page
@app.route('/edit_student/<int:std_id>', methods=['GET', 'POST'])
def edit_student(std_id):

    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':

        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mob_no']
        email = request.form['email']
        course_name = request.form['course_name']

        query = """
            UPDATE students
            SET
                first_name = %s,
                last_name = %s,
                gender = %s,
                mob_no = %s,
                email = %s,
                course_name = %s
            WHERE std_id = %s
        """

        cursor.execute(query, (
            first_name,
            last_name,
            gender,
            mobile_number,
            email,
            course_name,
            std_id
        ))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect('/students')

    query = """
        SELECT *
        FROM students
        WHERE std_id = %s
    """

    cursor.execute(query, (std_id,))
    student = cursor.fetchone()

    cursor.close()
    connection.close()

    if not student:
        return redirect('/students')

    return render_template(
        'edit_student.html',
        student=student
    )


# Delete Student
@app.route('/delete_student/<int:std_id>')
def delete_student(std_id):

    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        DELETE FROM students
        WHERE std_id = %s
    """

    cursor.execute(query, (std_id,))

    connection.commit()

    cursor.close()
    connection.close()

    return redirect('/students')


# Attendance Page
@app.route('/attendance', methods=['GET', 'POST'])
def attendance():

    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':

        std_id = request.form['std_id']
        attendance_date = request.form['attendance_date']
        attendance_status = request.form['attendance_status']
        remark = request.form['remark']

        query = """
            INSERT INTO attendance
            (
                std_id,
                attendance_date,
                attendance_status,
                remark
            )
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(query, (
            std_id,
            attendance_date,
            attendance_status,
            remark
        ))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect('/attendance')

    query = """
        SELECT std_id, first_name, last_name
        FROM students
        ORDER BY first_name ASC
    """

    cursor.execute(query)
    student_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'attendance.html',
        students=student_list
    )


# Attendance Report Page
@app.route('/attendance_report')
def attendance_report():

    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            attendance.attendance_id,
            attendance.std_id,
            attendance.attendance_date,
            attendance.attendance_status,
            attendance.remark,
            students.first_name,
            students.last_name,
            students.course_name
        FROM attendance
        INNER JOIN students
            ON attendance.std_id = students.std_id
        ORDER BY attendance.attendance_id DESC
    """

    cursor.execute(query)
    attendance_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'attendance_record.html',
        attendance_record=attendance_list
    )


# Add Task Page
@app.route('/add_task', methods=['GET', 'POST'])
def add_task():

    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'POST':

        task_name = request.form['task_name']
        task_description = request.form['task_description']
        due_date = request.form['due_date']
        maximum_marks = request.form['maximum_marks']

        connection = get_database_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO tasks
            (
                task_name,
                task_description,
                due_date,
                maximum_marks
            )
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(query, (
            task_name,
            task_description,
            due_date,
            maximum_marks
        ))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect('/tasks')

    return render_template('add_task.html')


# Task List Page
@app.route('/tasks')
def tasks():

    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT *
        FROM tasks
        ORDER BY task_id DESC
    """

    cursor.execute(query)
    task_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'tasks.html',
        tasks=task_list
    )


# Assign Task to Student
@app.route('/assign_task', methods=['GET', 'POST'])
def assign_task():

    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':

        std_id = request.form['std_id']
        task_id = request.form['task_id']
        submission_status = request.form['submission_status']
        marks_obtained = request.form['marks_obtained']
        remarks = request.form['remarks']

        query = """
            INSERT INTO student_tasks
            (
                std_id,
                task_id,
                marks_obtained,
                submission_date,
                submission_status,
                remarks
            )
            VALUES (%s, %s, %s, CURDATE(), %s, %s)
        """

        cursor.execute(query, (
            std_id,
            task_id,
            marks_obtained,
            submission_status,
            remarks
        ))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect('/student_tasks')

    cursor.execute("""
        SELECT *
        FROM students
        ORDER BY first_name ASC
    """)

    students = cursor.fetchall()

    cursor.execute("""
        SELECT *
        FROM tasks
        ORDER BY task_id DESC
    """)

    tasks_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'assign_task.html',
        students=students,
        tasks=tasks_list
    )


# Student Task Report Page
@app.route('/student_tasks')
def student_tasks():

    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            student_tasks.student_task_id,
            student_tasks.std_id,
            student_tasks.task_id,
            student_tasks.submission_status,
            student_tasks.marks_obtained,
            student_tasks.submission_date,
            student_tasks.remarks,
            students.first_name,
            students.last_name,
            tasks.task_name,
            tasks.maximum_marks
        FROM student_tasks
        INNER JOIN students
            ON student_tasks.std_id = students.std_id
        INNER JOIN tasks
            ON student_tasks.task_id = tasks.task_id
        ORDER BY student_tasks.student_task_id DESC
    """

    cursor.execute(query)
    task_records = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'student_tasks.html',
        task_records=task_records
    )


# Attendance Summary
@app.route('/attendance_summary')
def attendance_summary():

    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            attendance_date,
            COUNT(attendance_id) AS total_records,
            SUM(
                CASE
                    WHEN attendance_status = 'Present'
                    THEN 1 ELSE 0
                END
            ) AS total_present,
            SUM(
                CASE
                    WHEN attendance_status = 'Absent'
                    THEN 1 ELSE 0
                END
            ) AS total_absent,
            SUM(
                CASE
                    WHEN attendance_status = 'Leave'
                    THEN 1 ELSE 0
                END
            ) AS total_leave
        FROM attendance
        GROUP BY attendance_date
        ORDER BY attendance_date DESC
    """

    cursor.execute(query)
    attendance_summary_records = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'attendance_summary.html',
        attendance_summary_records=attendance_summary_records
    )


# Performance Report Page
@app.route('/performance_report')
def performance_report():

    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            students.std_id,
            students.first_name,
            students.last_name,
            students.course_name,

            COUNT(student_tasks.student_task_id) AS total_tasks,

            COALESCE(
                SUM(student_tasks.marks_obtained), 0
            ) AS total_marks,

            COALESCE(
                AVG(student_tasks.marks_obtained), 0
            ) AS average_marks,

            COALESCE(
                SUM(
                    CASE
                        WHEN student_tasks.submission_status = 'Submitted'
                        THEN 1
                        ELSE 0
                    END
                ), 0
            ) AS submitted_tasks

        FROM students

        LEFT JOIN student_tasks
            ON students.std_id = student_tasks.std_id

        GROUP BY
            students.std_id,
            students.first_name,
            students.last_name,
            students.course_name

        ORDER BY total_marks DESC
    """

    cursor.execute(query)
    performance_records = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'performance_report.html',
        performance_records=performance_records
    )


# Run Flask Application
if __name__ == '__main__':
    app.run(debug=True)
