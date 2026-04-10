from flask import *
from flask_sqlalchemy import *
from models import *
from datetime import datetime
app  = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///model_database.sqlite3"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

app.secret_key = "jnsvlk@06"
@app.route("/")
@app.route("/home")
def home() :
    return render_template("home.html")

@app.route("/student/login",methods = ["GET","POST"])
def student_login():
    if request.method == "POST":
        student_id = request.form.get("student_id")
        password = request.form.get("password")
        student = Student.query.filter_by(student_id=student_id).first()
        
        if student :
            user = User.query.get(student.user_id)
            if user.account_status != "active":
             return "<h3>Your account is restricted or blasklisted</h3>"
        if student :
            print("hello")
            if user and user.password == password :
              session["user_id"] =user.user_id
              session["role_id"] = 1
              return redirect("/student/dashboard")
            else :
              return render_template("invalid_page.html")
        else :
              return render_template("invalid_page.html")
    return render_template("student_login.html")

@app.route("/company/login",methods = ["GET" ,"POST"])
def company_login():
    if request.method == "POST":
        company_id = request.form.get("company_id")
        password = request.form.get("password")
        company = Company.query.filter_by(company_id=company_id).first()
        
        if company :
            user = User.query.get(company.user_id)
            if user.account_status != "active":
             return "<h3>Your account is restricted or blasklisted</h3>"
            if company.approval_status == "pending" :
                return "<h1> waiting for admin approval</h1>"
            if company.approval_status == "rejected" :
                return "<h1> your company has been rejected or blacklisted </h1> <p>contact admin for info</p> "
            if user and user.password == password :
              session["user_id"] =user.user_id
              session["role_id"] = 2
              return redirect("/company/dashboard")
            else :
              return render_template("invalid_page.html")
        else :
              return render_template("invalid_page.html")
        

    return render_template("company_login.html")

@app.route("/admin/login" , methods = ["GET", "POST"])
def admin_login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        user = User.query.filter_by(email=email, role_id=3).first()
        if user and user.password == password:
            session["user_id"] = user.user_id
            session["role_id"] = 3
            return redirect("/admin/dashboard")
        else :
          flash("inlavid credentials")
          return render_template("invalid_page.html")
  
    
    
    return render_template("admin_login.html")

@app.route("/student/register",methods = ["GET","POST"])
def student_register():
    if request.method == "POST" :
        name = request.form.get("name")
        student_id = request.form.get("student_id")
        email = request.form.get("email")
        password = request.form.get("password")
        department = request.form.get("department")
        cgpa = request.form.get("cgpa")
        passing_year = request.form.get("passing_year")
        skill = request.form.getlist("skills[]")
        skills = ",".join(skill)
        resume = request.form.get("resume")
       
        user = User(email=email,password=password,role_id=1)
        db.session.add(user)
        db.session.commit()
        student = Student(user_id=user.user_id,student_id= student_id,name=name,department=department,cgpa=cgpa,passing_year=passing_year,skills=skills,resume=resume)
        db.session.add(student)
        db.session.commit()
        
        return redirect("/student/login")
            
    return render_template("student_register.html")

@app.route("/company/register" , methods = ["GET","POST"])
def company_register():
    if request.method == "POST":
        company_name = request.form.get("company_name")
        company_id = request.form.get("company_id")
        email = request.form.get("email")
        password = request.form.get("password")
        field = request.form.get("field")
        description = request.form.get("description")
        website = request.form.get("website")
        hr_contact = request.form.get("hr_contact")

        user = User(email=email,password=password,role_id=2)
        db.session.add(user)
        db.session.commit()
        company = Company(user_id=user.user_id,company_name=company_name,company_id=company_id,field=field,website=website,hr_contact=hr_contact,description=description)
        db.session.add(company)
        db.session.commit()
        
        return redirect("/company/login")
    return render_template("company_register.html")



@app.route("/student/dashboard")
def stud_dashboard() :
    if "user_id" not in session or session.get("role_id") != 1 :
        return redirect("/student/login")
    student = Student.query.filter_by(user_id=session["user_id"]).first()
   
    total_drives = PlacementDrive.query.count()
    applied_count = Application.query.filter_by(student_id=student.student_id).count()
    notifications = Application.query.filter(Application.student_id == student.student_id,Application.status != "applied").all()
    
    return render_template("student_dashboard.html",student = student,total_drives=total_drives,applied_count=applied_count,notifications=notifications)

@app.route("/student/drives")
def student_drive() :
    if "user_id" not in session or session.get("role_id") != 1 :
        return redirect("/student/login")
    
    student = Student.query.filter_by(user_id=session["user_id"]).first()
    drives = PlacementDrive.query.filter(PlacementDrive.approval_status == "approved",PlacementDrive.drive_status != "cancelled").all()
    drives = update_drive_status(drives)
    data =[]
    for d in drives :
        company = Company.query.get(d.company_id)
        application = Application.query.filter_by(student_id =student.student_id , drive_id = d.drive_id).first()
        data.append(
            {
                "drive" : d,
                "drive_id" : d.drive_id,
                "company_id": company.company_id, 
                "company_name" : company.company_name,
                "drive_title" : d.drive_title,
                "application_deadline" : d.application_deadline.strftime('%Y-%m-%d'),
                "drive_status" : d.drive_status,
                "applied" : True if application else False
            }
        )
    
    return render_template("student_drives.html" , drives =data)

@app.route("/student/drives/<int:drive_id>")
def student_drive_details(drive_id) :
    if "user_id" not in session or session.get("role_id") != 1 :
        return redirect("/student/login")
    student = Student.query.filter_by(user_id=session["user_id"]).first()
    drive = PlacementDrive.query.get(drive_id)
    jobs = JobPosition.query.filter_by(drive_id=drive_id).all()
    eligibility = JobEligibility.query.filter_by(drive_id=drive_id).all()
    eligible = False
    now = datetime.now().date()
    
    if drive.application_deadline and drive.application_deadline < now:
      drive.drive_status = "closed"
    company = Company.query.get(drive.company_id)
    for e in eligibility :
        if (student.department in e.department ) and (student.cgpa >= e.min_cgpa) :
            eligible = True
            break    
    existing = Application.query.filter_by(student_id=student.student_id,drive_id=drive_id).first()
    
        
    return render_template("student_drive_details.html",drive=drive,jobs=jobs,eligibility=eligibility,existing = existing,eligible = eligible)

@app.route("/student/company/<company_id>")
def student_company(company_id):

    if "user_id" not in session or session.get("role_id") != 1:
        return redirect("/student/login")

    company = Company.query.get(company_id)
    return render_template("company_details.html", company=company)

@app.route("/student/application/<int:drive_id>",methods = ["GET", "POST"])
def student_application(drive_id) :
    if "user_id" not in session or session.get("role_id") != 1 :
        return redirect("/student/login")
    
    status = request.form.get("status")
    student = Student.query.filter_by(user_id=session["user_id"]).first()
    drive = PlacementDrive.query.get(drive_id)
    company = Company.query.get(drive.company_id)
    user = User.query.get(company.user_id)
    eligibility = JobEligibility.query.filter_by(drive_id=drive_id).all()
    job_position = JobPosition.query.filter_by(drive_id=drive.drive_id).first()
    eligible = False
    for e in eligibility :
        if (student.department in e.department ) and (student.cgpa >= e.min_cgpa) :
            eligible = True
            break    
    if company.approval_status != "approved" or user.account_status != "active" :
        return "company not allowed"
    existing = Application.query.filter_by(student_id=student.student_id,drive_id=drive_id).first()
    if status == "withdrawn":
        if existing:
            db.session.delete(existing)
            db.session.commit()
        return redirect(f"/student/drives/{drive_id}")
    
    if existing :
        return redirect(f"/student/drives/{drive_id}")

    now = datetime.now()
    application = Application(student_id=student.student_id,drive_id=drive_id,applied_at=now , status = status,preferred_job_title=job_position.job_title)
    db.session.add(application)
    db.session.commit()
    print("Drive ID:", drive.drive_id)
    print("Job Position:", job_position)   
    return redirect(f"/student/drives/{drive_id}")
   
@app.route("/student/my_applications")
def student_my_applications() :
    if "user_id" not in session or session.get("role_id") != 1 :
        return redirect("/student/login")
    student = Student.query.filter_by(user_id=session["user_id"]).first()
    applications = Application.query.filter_by(student_id=student.student_id).all()
    data = []
    for app in applications:
     drive = PlacementDrive.query.get(app.drive_id)
     data.append({
        "title": drive.drive_title,
        "job_title" : app.preferred_job_title,
        "status": app.status,
        "applied_at": app.applied_at.strftime('%Y-%m-%d'),
        "job_title" : app.preferred_job_title
    })

    return render_template("student_my_applications.html", applications = data)

@app.route("/student/profile")
def student_profile() :
    if "user_id" not in session or session.get("role_id") != 1 :
        return redirect("/student/login")
    
    student = Student.query.filter_by(user_id = session["user_id"]).first()
    user = User.query.get(session["user_id"])

        
    return render_template("student_profile.html" , student =student , user = user)

@app.route("/student/profile/update" ,methods = ["GET" ,"POST"])
def student_profile_update():
    if "user_id" not in session or session.get("role_id") != 1 :
        return redirect("/student/login")
    
    student = Student.query.filter_by(user_id = session["user_id"]).first()
    user = User.query.get(session["user_id"])
    
    student.name = request.form.get("name")
    user.email = request.form.get("email")
    password = request.form.get("password")
    if password :
        user.password = password
    
    student.cgpa = request.form.get("cgpa")
    student.passing_year = request.form.get("passing_year")
   
    if isinstance(student.skills,list):
        existing=student.skills
    else :
        existing = student.skills.split(", ") if student.skills else []
    new_skills = request.form.getlist("new_skills")
    if isinstance(new_skills,list):
        new = [s.strip() for s in new_skills]
    elif new_skills :
        new = [s.strip() for s in new_skills.split(",")]
    else :
        new =[]

    combined = list(set(existing + new))   
    student.skills = ", ".join(combined)
    student.resume = request.form.get("resume")
    
    db.session.commit()
    
    
    return redirect(request.referrer)


@app.route("/student/details/<student_id>")
def student_details(student_id):

    if "user_id" not in session:
        return redirect("/")

    student = Student.query.filter_by(student_id=student_id).first()

    return render_template("student_details.html", student=student)

@app.route("/company/dashboard")
def comp_dashboard():
    if "user_id" not in session or session.get("role_id") != 2 :
        return redirect("/company/login")
    
    company = Company.query.filter_by(user_id = session["user_id"]).first()
    total_drives = PlacementDrive.query.filter_by(company_id=company.company_id).count()
    active_drives = PlacementDrive.query.filter_by(company_id=company.company_id , approval_status = "approved" ).count()
    
    notifications = PlacementDrive.query.filter(PlacementDrive.company_id == company.company_id,PlacementDrive.approval_status != "pending").all()
    notifications = update_drive_status(notifications)

    
    return render_template("company_dashboard.html",total_drives=total_drives,active_drives=active_drives,notifications=notifications)

@app.route("/company/create_drive", methods = ["GET" , "POST"])
def create_drive():
    if "user_id" not in session or session.get("role_id") != 2 :
        return redirect("/company/login")
    company = Company.query.filter_by(user_id=session["user_id"]).first()
    
    if request.method == "POST" :
        drive_title = request.form.get("drive_title")
        drive_description = request.form.get("drive_description")
        deadline_str = request.form.get("application_deadline")
        deadline = datetime.strptime(deadline_str, "%Y-%m-%d").date()
        
        job_title = request.form.get("job_title")
        job_description = request.form.get("job_description")
        salary_range = request.form.get("salary_range")
        location = request.form.get("location")
        skill = request.form.getlist("skills[]")
        skills = ",".join(skill)
        
        dept = request.form.getlist("department[]")
        department = ",".join(dept)
        min_cgpa = request.form.get("min_cgpa")

        add_drive = PlacementDrive(company_id = company.company_id,drive_title=drive_title,drive_description=drive_description,application_deadline=deadline,drive_status = "open" , approval_status = "pending")
        db.session.add(add_drive)
        db.session.commit()
        add_job = JobPosition(drive_id=add_drive.drive_id,job_title=job_title,job_description=job_description,salary_range=salary_range,location=location,skills=skills)
        db.session.add(add_job)
        db.session.commit()
        add_criteria = JobEligibility(drive_id=add_job.drive_id,job_title=add_job.job_title,department=department,min_cgpa=min_cgpa)
        db.session.add(add_criteria)
        db.session.commit()
    
    return render_template("company_create_drive.html")

def update_drive_status(drives):
    today = datetime.now().date()
    if isinstance(drives, PlacementDrive):
        if drives.drive_status != "cancelled" :
          if drives.application_deadline and drives.application_deadline < today:
            drives.drive_status = "closed"
          return drives

    for d in drives:
        if d.drive_status == "cancelled":
            continue
        if d.application_deadline and d.application_deadline < today:
            d.drive_status = "closed"

    return drives


@app.route("/company/drives")
def company_drive() :
    if "user_id" not in session or session.get("role_id") != 2 :
        return redirect("/company/login")
    company = Company.query.filter_by(user_id = session["user_id"]).first()

    drives = PlacementDrive.query.filter(PlacementDrive.company_id == company.company_id,PlacementDrive.approval_status.in_(["approved","pending"])).all()
    drives = update_drive_status(drives)
    return render_template("company_drives.html" , drives =drives)

@app.route("/drive/<int:drive_id>")
def company_manage_drive(drive_id):
    if "user_id" not in session or session.get("role_id") != 2 :
        return redirect("/company/login")
    
    company = Company.query.filter_by(user_id = session["user_id"]).first()
    drive = PlacementDrive.query.get(drive_id)
    drive = update_drive_status(drive)
    jobs = JobPosition.query.filter_by(drive_id=drive_id)

    eligibility = JobEligibility.query.filter_by(drive_id=drive_id).all()

    return render_template("company_manage_drive.html",drive=drive,jobs=jobs,eligibility=eligibility)

@app.route("/company/drives/<int:drive_id>/applicants")
def company_drive_applicants(drive_id):
    if "user_id" not in session or session.get("role_id") != 2 :
        return redirect("/company/login")
    company = Company.query.filter_by(user_id = session["user_id"]).first()
    drive = PlacementDrive.query.get(drive_id)
    
    applications = Application.query.filter_by(drive_id = drive_id).all()
    return render_template("company_drive_applicants.html" ,applications=applications)
 
@app.route("/company/application/<int:application_id>/update",methods = ["POST"])
def application_status(application_id) :
    if "user_id" not in session or session.get("role_id") != 2 :
        return redirect("/company/login")
    
    status = request.form.get("status")
    application = Application.query.get(application_id)
    application.status = status
    db.session.commit()
    
    return redirect(request.referrer) 
    
    
@app.route("/company/profile")
def company_profile() :
    if "user_id" not in session or session.get("role_id") != 2 :
        return redirect("/company/login")
    
    company = Company.query.filter_by(user_id = session["user_id"]).first()
    user = User.query.get(session["user_id"])

        
    return render_template("company_profile.html" , company =company , user = user)

@app.route("/company/profile/update" ,methods = ["GET" ,"POST"])
def company_profile_update():
    if "user_id" not in session or session.get("role_id") != 2 :
        return redirect("/company/login")
    
    company = Company.query.filter_by(user_id = session["user_id"]).first()
    user = User.query.get(session["user_id"])
    
    company.name = request.form.get("company_name")
    user.email = request.form.get("email")
    password = request.form.get("password")
    if password :
        user.password = password
    company.description = request.form.get("description")
   
    company.website = request.form.get("website")
    company.hr_contact = request.form.get("hr_contact")
    
    db.session.commit()
    
    
    return redirect(request.referrer)
  
@app.route("/admin/dashboard")
def admin_dashboard():
    if "user_id" not in session or session.get("role_id") != 3:
        return redirect("/admin/login")
    
    companies = Company.query.filter_by(approval_status="pending").all()
    drives = PlacementDrive.query.filter_by(approval_status="pending").all()
    
    total_users = User.query.count()
    total_students = Student.query.count()
    total_companies = Company.query.count()
    total_drives = PlacementDrive.query.count()
    
    return render_template("admin_dashboard.html", companies=companies ,drives = drives , total_users=total_users, total_students=total_students,total_companies=total_companies,total_drives=total_drives)

@app.route("/admin/companies" ,)
def admin_companies() :
    if "user_id" not in session or session.get("role_id") != 3:
        return redirect("/admin/login")
    companies = Company.query.filter(Company.approval_status.in_(["pending","approved"])).all()
    
    return render_template("admin_companies.html", companies=companies)
    
@app.route("/admin/company/<company_id>")
def admin_company(company_id):

    if "user_id" not in session or session.get("role_id") != 3:
        return redirect("/admin/login")

    company = Company.query.get(company_id)

    drives = PlacementDrive.query.filter_by(company_id=company_id).all()

    return render_template("company_details.html", company=company, drives=drives)
@app.route("/admin/company/<company_id>/update", methods=["POST"])
def update_company_status(company_id):

    if session.get("role_id") != 3:
        return "Unauthorized"

    status = request.form.get("status")

    company = Company.query.get(company_id)
    user = User.query.get(company.user_id)
    user.account_status = status

    if company.approval_status != "approved" or status != "active":
        drives = PlacementDrive.query.filter_by(company_id=company.company_id).all()
        for d in drives:
            d.drive_status = "cancelled"
    db.session.commit()
    return redirect(request.referrer)

@app.route("/admin/drives" ,)
def admin_drives() :
    if "user_id" not in session or session.get("role_id") != 3:
        return redirect("/admin/login")
    drives = PlacementDrive.query.filter(PlacementDrive.approval_status.in_(["pending","approved"])).all()
    
    return render_template("admin_drives.html", drives=drives)

@app.route("/admin/drives/<int:drive_id>")
def admin_drive_details(drive_id) :
    if "user_id" not in session or session.get("role_id") != 3 :
        return redirect("/student/login")
    
    drive = PlacementDrive.query.get(drive_id)

    jobs = JobPosition.query.filter_by(drive_id=drive_id).all()

    eligibility = JobEligibility.query.filter_by(drive_id=drive_id).all()

    return render_template("admin_drive_details.html",drive=drive,jobs=jobs,eligibility=eligibility)

@app.route("/admin/drives/<int:drive_id>/applicants")
def admin_drive_applicants(drive_id):
    if "user_id" not in session or session.get("role_id") != 3 :
        return redirect("/admin/login")
    
    
    applications = Application.query.filter_by(drive_id=drive_id).all()
    return render_template("admin_drive_applicants.html" ,applications=applications)

@app.route("/admin/student")
def admin_students() :
    if "user_id" not in session or session.get("role_id") != 3 :
        return redirect("/admin/login")
    students = Student.query.all()
    data =[]
    for s in students:
        user = User.query.get(s.user_id)

        data.append({
            "student": s,
            "name" :s.name,
            "student_id" : s.student_id,
            "status": user.account_status,
            "user_id" : user.user_id
        })

    
    return render_template("admin_students.html", students=data)
    
@app.route("/admin/student/<student_id>/update", methods=["POST"])
def update_student_status(student_id):

    if session.get("role_id") != 3:
        return "Unauthorized"

    status = request.form.get("status")

    student = Student.query.get(student_id)
    user = User.query.get(student.user_id)
    user.account_status = status
    db.session.commit()
    return redirect(request.referrer)

@app.route("/approve_company/<company_id>")
def approve_company(company_id):
    if session.get("role_id") != 3:
        return "Unauthorized login"

    company = Company.query.get(company_id)
    company.approval_status = "approved"
    db.session.commit()
    return redirect("/admin/companies")


@app.route("/reject_company/<company_id>")
def reject_company(company_id):

    company = Company.query.get(company_id)
    company.approval_status = "rejected"

    drives = PlacementDrive.query.filter_by(company_id=company_id).all()


    for d in drives:
        d.approval_status = "rejected"
        d.drive_status = "cancelled"
        
    applications = Application.query.filter_by(drive_id=d.drive_id).all()
    for app in applications:
        app.status = "rejected"


    db.session.commit()
    return redirect("/admin/companies")

@app.route("/approve_drive/<int:drive_id>")
def approve_drive(drive_id):
    if session.get("role_id") != 3:
        return "Unauthorized"

    drive = PlacementDrive.query.get(drive_id)
    drive.approval_status = "approved"

    db.session.commit()

    return redirect("/admin/drives")

@app.route("/reject_drive/<int:drive_id>")
def reject_drive(drive_id):
    if session.get("role_id") != 3:
        return "Unauthorized"

    drive = PlacementDrive.query.get(drive_id)
    drive.approval_status = "reject"

    db.session.commit()

    return redirect("/admin/drives")

@app.route("/logout")
def logout() :
    session.clear()
    return redirect("/")

def add_roles():
    roles = [
        (1, "student"),
        (2, "company"),
        (3, "admin")
    ]
    for r_id, r_name in roles:
        existing = Role.query.filter_by(role_id=r_id).first()
        if not existing:
            role = Role(role_id=r_id, role_name=r_name)
            db.session.add(role)

    db.session.commit()

def add_admin():
    existing_admin = User.query.filter_by(role_id=3).first()
    if not existing_admin:
        admin = User(
            email="admin@pathcarys.com",
            password="qwer",   
            role_id=3,
            account_status="active"
        )
        db.session.add(admin)
        db.session.commit()

if __name__ == "__main__" :
    with app.app_context():
     db.create_all()
     add_roles()
     add_admin()
     
    app.run(debug=True)
