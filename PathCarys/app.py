from flask import *
from flask_sqlalchemy import *
from models import *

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
            print("hello")
            if user and user.password == password :
              session["user_id"] =user.user_id
              session["role_id"] = 1
            return redirect("/student/dashboard")
        else :
            return "<h1> invalid credentials </h1>"
    return render_template("student_login.html")

@app.route("/company/login",methods = ["GET" ,"POST"])
def company_login():
    if request.method == "POST":
        company_id = request.form.get("company_id")
        password = request.form.get("password")
        company = Company.query.filter_by(company_id=company_id).first()
        if company :
            user = User.query.get(company.user_id)
            if company.approval_status == "pending" :
                return "<h1> waiting for admin approval</h1>"
            if user and user.password == password :
              session["user_id"] =user.user_id
              session["role_id"] = 2
            return redirect("/company/dashboard")
        else :
            return "<h1> invalid credentials </h1>"
        

    return render_template("company_login.html")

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
       
        user = User(email=email,password=password,role_id=1)
        db.session.add(user)
        db.session.commit()
        student = Student(user_id=user.user_id,student_id= student_id,name=name,department=department,cgpa=cgpa,passing_year=passing_year,skills=skills)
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
        field = request.form.get("department")
        website = request.form.get("website")
        hr_contact = request.form.get("hr_contact")

        user = User(email=email,password=password,role_id=2)
        db.session.add(user)
        db.session.commit()
        company = Company(user_id=user.user_id,company_name=company_name,company_id=company_id,field=field,website=website,hr_contact=hr_contact)
        db.session.add(company)
        db.session.commit()
        
        return redirect("/company/login")
    return render_template("company_register.html")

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
          return "<h1>invalid credentials</h1>"

    return render_template("admin_login.html")

@app.route("/student/dashboard")
def stud_dashboard() :
    return "<h1>student dashboard</h1>"

@app.route("/company/dashboard")
def comp_dashboard():
    return "<h1>company dashboard</h1>"

@app.route("/admin/dashboard")
def admin_dashboard():
    if "user_id" not in session or session.get("role_id") != 3:
        return redirect("/admin/login")
    companies = Company.query.filter_by(approval_status="pending").all()
    return render_template("admin_dashboard.html", companies=companies)


@app.route("/approve_company/<company_id>")
def approve_company(company_id):
    if session.get("role_id") != 3:
        return "Unauthorized login"

    company = Company.query.get(company_id)
    company.approval_status = "approved"

    db.session.commit()

    return redirect("/admin/dashboard")





if __name__ == "__main__" :
    with app.app_context():
     db.create_all()
     
    app.run(debug=True)