# PathCarys database implemented programmatically using Flask-SQLAlchemy
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///model_database.sqlite3"
db = SQLAlchemy(app)


class Role(db.Model) :
    role_id = db.Column(db.Integer , primary_key=True)
    role_name = db.Column(db.String(20), unique=True, nullable=False) 
    
class User(db.Model) :
    user_id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(40), unique=True, nullable=False)
    password = db.Column(db.String(40), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('role.role_id'))
    account_status = db.Column(db.String(20), default="active")
    
class Student(db.Model) :
    student_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.user_id'), unique=True)
    name = db.Column(db.String(40), nullable=False)
    department = db.Column(db.String(20))
    cgpa = db.Column(db.Float)
    passing_year = db.Column(db.Integer)
    skills = db.Column(db.String(200))
    resume = db.Column(db.String(50))

class Company(db.Model):
    company_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.user_id'), unique=True)
    company_name = db.Column(db.String(20))
    description = db.Column(db.String(200))
    field = db.Column(db.String(20))
    website = db.Column(db.String(50))
    hr_contact = db.Column(db.String(40))
    approval_status = db.Column(db.String(20), default="pending")

class PlacementDrive(db.Model):
    drive_id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('company.company_id'))
    drive_title = db.Column(db.String(100))
    application_deadline = db.Column(db.DateTime)
    drive_status = db.Column(db.String(20))
    approval_status = db.Column(db.String(20) ,default="upcoming")

class JobPosition(db.Model):
    drive_id = db.Column(db.Integer, db.ForeignKey('placement_drive.drive_id'), primary_key=True)
    job_title = db.Column(db.String(20), primary_key=True)
    job_description = db.Column(db.String(200))
    salary_range = db.Column(db.String(30))
    location = db.Column(db.String(30))
    skills = db.Column(db.String(200)) 

class JobEligibility(db.Model):
    drive_id = db.Column(db.Integer, primary_key=True)
    job_title = db.Column(db.String(100), primary_key=True)
    department = db.Column(db.String(50), primary_key=True)
    min_cgpa = db.Column(db.Float)

    __table_args__ = (
        db.ForeignKeyConstraint(
            ['drive_id', 'job_title'],
            ['job_position.drive_id', 'job_position.job_title']
        ),
    )

class Application(db.Model):
    application_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.student_id'))
    drive_id = db.Column(db.Integer, db.ForeignKey('placement_drive.drive_id'))
    preferred_job_title = db.Column(db.String(100))
    status = db.Column(db.String(50), default="applied")
    applied_at = db.Column(db.DateTime)

    __table_args__ = (
        db.UniqueConstraint('student_id', 'drive_id', name='unique_application_per_drive'),
    )
    
class Placement(db.Model):
    placement_id = db.Column(db.Integer, primary_key=True)
    app_id = db.Column(db.Integer, db.ForeignKey('application.application_id'))
    job_title = db.Column(db.String(100))  
    final_salary = db.Column(db.Float)
    location = db.Column(db.String(100))
    join_date = db.Column(db.String(50))



if __name__ == "__main__" :
    with app.app_context():
     db.create_all()
    
    app.run(debug=True)
