from database import db
from flask_login import UserMixin
from datetime import datetime

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    role = db.Column(db.String(50), nullable=False)  # 'admin', 'student', 'parent'

class Parent(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True)
    name = db.Column(db.String(150), nullable=False)
    mobile = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(150))
    
    # Relationships
    students = db.relationship('Student', backref='parent', lazy=True)
    feedbacks = db.relationship('Feedback', backref='parent', lazy=True)
    user = db.relationship('User')

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True)
    parent_id = db.Column(db.Integer, db.ForeignKey('parent.id'))
    
    user = db.relationship('User')
    name = db.Column(db.String(150), nullable=False)
    roll_number = db.Column(db.String(50), unique=True, nullable=False)
    gender = db.Column(db.String(20), nullable=False)
    batch_year = db.Column(db.String(20), nullable=False)
    current_semester = db.Column(db.Integer, nullable=False)
    group = db.Column(db.String(50), nullable=False) # CSE, ECE, CSM
    mobile = db.Column(db.String(20), nullable=False)
    percentage_10th = db.Column(db.Float)
    percentage_12th = db.Column(db.Float)
    
    # Relationships
    academic_records = db.relationship('AcademicRecord', backref='student', lazy=True)

class AcademicRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    gpa = db.Column(db.Float) # or percentage
    attendance = db.Column(db.Float, nullable=False) # Percentage
    backlogs = db.Column(db.Integer, default=0)
    behavior_score = db.Column(db.Integer, default=10) # Scale 1-10 or similar
    
    # Constraints to ensure one record per semester per student
    __table_args__ = (db.UniqueConstraint('student_id', 'semester', name='_student_semester_uc'),)

class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    parent_id = db.Column(db.Integer, db.ForeignKey('parent.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    reply = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
