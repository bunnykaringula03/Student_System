from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from database import db
from models import User, Student, Parent, AcademicRecord, Feedback
from ml_engine import predictor
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///student_system.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Routes ---

@app.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        elif current_user.role == 'student':
            return redirect(url_for('student_dashboard'))
        elif current_user.role == 'parent':
            return redirect(url_for('parent_dashboard'))
    return render_template('index.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')
    role = request.form.get('role')

    user = User.query.filter_by(username=username, role=role).first()
    if user and check_password_hash(user.password, password):
        login_user(user)
        if role == 'admin':
            return redirect(url_for('admin_dashboard'))
        elif role == 'student':
            return redirect(url_for('student_dashboard'))
        elif role == 'parent':
            return redirect(url_for('parent_dashboard'))
    else:
        flash('Invalid credentials', 'error')
        return redirect(url_for('index'))

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

# --- Admin Routes ---

@app.route('/admin')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        return redirect(url_for('index'))
    students = Student.query.all()
    feedbacks = Feedback.query.all()
    return render_template('admin_dashboard.html', students=students, feedbacks=feedbacks)

@app.route('/admin/add_student', methods=['POST'])
@login_required
def add_student():
    if current_user.role != 'admin': return redirect(url_for('index'))
    
    # Form data
    name = request.form.get('name')
    roll = request.form.get('roll_number')
    gender = request.form.get('gender')
    batch = request.form.get('batch_year')
    sem = int(request.form.get('current_semester'))
    group = request.form.get('group')
    mobile = request.form.get('mobile')
    p10 = float(request.form.get('percentage_10th'))
    p12 = float(request.form.get('percentage_12th'))
    
    # Create User for Student
    student_user = User(username=roll, role='student', password=generate_password_hash('student123')) # Default password
    db.session.add(student_user)
    db.session.commit()
    
    # Create Student
    student = Student(
        user_id=student_user.id, name=name, roll_number=roll, gender=gender,
        batch_year=batch, current_semester=sem, group=group, mobile=mobile,
        percentage_10th=p10, percentage_12th=p12
    )
    db.session.add(student)
    db.session.commit()
    
    # Create Parent User and Parent Entry
    parent_username = f"p_{roll}"
    parent_user = User(username=parent_username, role='parent', password=generate_password_hash('parent123'))
    db.session.add(parent_user)
    db.session.commit()
    
    parent = Parent(user_id=parent_user.id, name=f"Parent of {name}", mobile=mobile, email="") # Placeholder
    db.session.add(parent)
    db.session.commit()
    
    # Link Parent to Student
    student.parent_id = parent.id
    db.session.commit()
    
    # Add Academic Record for Current Semester (Initial)
    record = AcademicRecord(
        student_id=student.id, semester=sem, gpa=0.0, attendance=0.0,
        backlogs=0, behavior_score=10
    )
    db.session.add(record)
    db.session.commit()
    
    flash('Student added successfully', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/update_academics/<int:student_id>', methods=['POST'])
@login_required
def update_academics(student_id):
    if current_user.role != 'admin': return redirect(url_for('index'))
    
    student = Student.query.get(student_id)
    sem = int(request.form.get('semester'))
    
    record = AcademicRecord.query.filter_by(student_id=student_id, semester=sem).first()
    if not record:
        record = AcademicRecord(student_id=student_id, semester=sem)
        db.session.add(record)
    
    record.gpa = float(request.form.get('gpa'))
    record.attendance = float(request.form.get('attendance'))
    record.backlogs = int(request.form.get('backlogs'))
    record.behavior_score = int(request.form.get('behavior_score'))
    
    db.session.commit()
    flash('Academic record updated', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/reply_feedback/<int:feedback_id>', methods=['POST'])
@login_required
def reply_feedback(feedback_id):
    if current_user.role != 'admin': return redirect(url_for('index'))
    feedback = Feedback.query.get(feedback_id)
    feedback.reply = request.form.get('reply')
    db.session.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/edit_student/<int:student_id>', methods=['POST'])
@login_required
def edit_student(student_id):
    if current_user.role != 'admin': return redirect(url_for('index'))
    
    student = Student.query.get_or_404(student_id)
    parent = student.parent
    
    # Update Student Details
    student.name = request.form.get('name')
    student.group = request.form.get('group')
    student.current_semester = int(request.form.get('current_semester'))
    
    new_roll = request.form.get('roll_number')
    if new_roll and new_roll != student.roll_number:
        # Check if new roll already exists
        if User.query.filter_by(username=new_roll).first():
            flash('Roll number already exists!', 'error')
            return redirect(url_for('admin_dashboard'))
            
        student.roll_number = new_roll
        # Update Usernames
        student.user.username = new_roll
        parent.user.username = f"p_{new_roll}"
        
    # Update Parent Details
    parent.name = request.form.get('parent_name')
    parent.mobile = request.form.get('parent_mobile')
    student.mobile = request.form.get('parent_mobile') # Assuming shared or updated
    
    db.session.commit()
    flash('Student details updated successfully', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete_student/<int:student_id>')
@login_required
def delete_student(student_id):
    if current_user.role != 'admin': return redirect(url_for('index'))
    
    student = Student.query.get_or_404(student_id)
    parent = student.parent
    
    # Delete Academic Records
    AcademicRecord.query.filter_by(student_id=student.id).delete()
    
    # Delete Student User
    if student.user:
        db.session.delete(student.user)
        
    # Delete Parent and Parent User (Assuming 1-1 for simplicity or check orphans)
    # For this system, we created a new parent for every student, so safe to delete
    if parent:
        # Delete Parent Feedbacks
        Feedback.query.filter_by(parent_id=parent.id).delete()
        if parent.user:
            db.session.delete(parent.user)
        db.session.delete(parent)
        
    db.session.delete(student)
    db.session.commit()
    
    flash('Student deleted successfully', 'success')
    return redirect(url_for('admin_dashboard'))

# --- Student Routes ---

@app.route('/student')
@login_required
def student_dashboard():
    if current_user.role != 'student': return redirect(url_for('index'))
    student = Student.query.filter_by(user_id=current_user.id).first()
    
    # Get Academic Records
    records = AcademicRecord.query.filter_by(student_id=student.id).order_by(AcademicRecord.semester).all()
    
    # ML Prediction (Based on latest semester record)
    current_record = records[-1] if records else None
    prediction = "N/A"
    reason = "No Data"
    
    if current_record:
        prediction, reason = predictor.predict(
            current_record.attendance,
            current_record.backlogs,
            current_record.behavior_score,
            current_record.gpa if current_record.gpa else 0.0
        )
        
    return render_template('student_dashboard.html', student=student, records=records, prediction=prediction, reason=reason)

# --- Parent Routes ---

@app.route('/parent')
@login_required
def parent_dashboard():
    if current_user.role != 'parent': return redirect(url_for('index'))
    parent = Parent.query.filter_by(user_id=current_user.id).first()
    # Assuming parent has one student for this MVP, or list all
    # The requirement says "his son", implying singular or we show list. 
    # I'll show all children
    children = parent.students
    
    children_data = []
    for child in children:
        records = AcademicRecord.query.filter_by(student_id=child.id).order_by(AcademicRecord.semester).all()
        current_record = records[-1] if records else None
        pred, reas = "N/A", "No Data"
        if current_record:
            pred, reas = predictor.predict(current_record.attendance, current_record.backlogs, current_record.behavior_score, current_record.gpa or 0)
        
        children_data.append({
            'details': child,
            'records': records,
            'prediction': pred,
            'reason': reas
        })
        
    return render_template('parent_dashboard.html', parent=parent, children_data=children_data, feedbacks=parent.feedbacks)

@app.route('/parent/send_feedback', methods=['POST'])
@login_required
def send_feedback():
    if current_user.role != 'parent': return redirect(url_for('index'))
    parent = Parent.query.filter_by(user_id=current_user.id).first()
    message = request.form.get('message')
    
    fb = Feedback(parent_id=parent.id, message=message)
    db.session.add(fb)
    db.session.commit()
    flash('Feedback sent', 'success')
    return redirect(url_for('parent_dashboard'))

# --- Helper to create DB ---
def create_db():
    with app.app_context():
        db.create_all()
        # Create Admin if not exists
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', role='admin', password=generate_password_hash('admin123'))
            db.session.add(admin)
            db.session.commit()
            print("Admin created: admin / admin123")

if __name__ == '__main__':
    create_db()
    app.run(debug=True)
