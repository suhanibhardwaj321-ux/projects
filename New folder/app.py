from flask import Flask,render_template,request,redirect,session
from db import Base,engine,SessionLocal
import models
from ai import analyze_resume
from PyPDF2 import PdfReader
import docx
import json
app=Flask(__name__)
app.secret_key="secret123"

Base.metadata.create_all(bind=engine)

#home
@app.route("/")
def home():
    if "user" in session:
        return redirect("/dashboard")
    return redirect("/login")

#----Signup route
@app.route("/signup",methods=["GET","POST"])
def signup():
    db=SessionLocal()

    if request.method=="POST":
        email=request.form.get("email")
        password=request.form.get("password")

        eaisting_user=db.query(models.User).filter_by(email=email).first()
        if eaisting_user:
            return "User already exists"
        
        user=models.User(email=email,password=password)
        db.add(user)
        db.commit()
        return redirect("/login")
    
    return render_template("signup.html")

#----Login route
@app.route("/login",methods=["GET","POST"])
def login():
    db=SessionLocal()

    if request.method=="POST":
        email=request.form.get("email")
        password=request.form.get("password")

        user=db.query(models.User).filter_by(email=email,password=password).first()
        if user:
            session["user"]=user.email
            return redirect("/dashboard")
        else:
            return "Invalid credentials"
        
    return render_template("login.html")

#---Dashboard route
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:
        return redirect("/login")
    result=None

    if request.method=="POST":
        user_goal=request.form.get("role")
        resume_text=request.form.get("resume")

        file=request.files.get("file")
        #file handling
        if file and file.filename != "":
            filename = file.filename.lower()
            if filename.endswith(".pdf"):
                try:
                    pdf_reader=PdfReader(file)
                    text=""
                    for page in pdf_reader.pages:
                        text+=page.extract_text() or ""
                    resume_text=text  
                except Exception as e:
                    result={"error":f"PDF error:{str(e)}"}

            elif filename.endswith(".docx"):
                try:
                    doc=docx.Document(file)
                    text=""
                    for para in doc.paragraphs:
                        text+=para.text+"\n"
                    resume_text=text
                except Exception as e:
                    result={"error":f"DOCX error:{str(e)}"} 
        if resume_text and user_goal: 
            try:
                result=analyze_resume(resume_text,user_goal)
                #save to db
                db=SessionLocal()   
                user=db.query(models.User).filter_by(email=session["user"]).first() 
                report=models.Report(
                    user_id=user.id,
                    resume_text=resume_text,
                    results=json.dumps(result)
                )

                db.add(report)
                db.commit()

            except Exception as e:
                result={"error":f"AI error:{str(e)}"}

    return render_template(
        "dashboard.html",
        user=session["user"],
        result=result
    )

#history route
@app.route("/history")
def history():
    if "user" not in session:
        return redirect("/login")
    db=SessionLocal()
    user=db.query(models.User).filter_by(email=session["user"]).first()
    reports=db.query(models.Report).filter_by(user_id=user.id).all()
    
    #convert json string > dict
    pasred_reports=[]
    for r in reports:
        try:
            parsed_result=json.loads(r.results)
        except:
            parsed_result=[]

        pasred_reports.append({
            "resume_text":r.resume_text,
            "results":parsed_result
        }) 

    return render_template("history.html",reports=pasred_reports)

#logout route
@app.route("/logout")
def logout():
    session.pop("user",None)
    return render_template("logout.html") 


if __name__=="__main__":
    app.run(debug=True)