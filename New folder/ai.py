import os
import json
from openai import OpenAI

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

ROLE_SKILLS = {
    "backend": ["python", "django", "flask", "fastapi", "sql", "postgresql", "mysql", "api", "rest", "microservices", "docker", "kubernetes"],
    "frontend": ["html", "css", "javascript", "react", "angular", "vue", "typescript", "ui", "ux", "bootstrap"],
    "data": ["python", "pandas", "numpy", "sql", "machine learning", "statistics", "data analysis", "visualization", "scikit-learn", "tensorflow"],
    "devops": ["docker", "kubernetes", "ci/cd", "jenkins", "git", "linux", "monitoring", "aws", "azure", "terraform"],
    "mobile": ["android", "ios", "react native", "flutter", "swift", "kotlin", "mobile app"],
}

DEFAULT_SKILLS = [
    "python", "sql", "communication", "problem solving", "teamwork", "git", "linux"
]

ROADMAP_TEMPLATES = {
    "python": "Build a strong Python foundation with projects and online tutorials.",
    "sql": "Practice SQL queries and database design using real datasets.",
    "docker": "Learn Docker containers and how to deploy applications with them.",
    "kubernetes": "Study Kubernetes basics and run a sample service on a cluster.",
    "react": "Build a React app and understand component-based UI development.",
    "aws": "Explore AWS services like EC2, S3, and IAM for cloud deployment.",
    "machine learning": "Complete hands-on ML projects using scikit-learn or TensorFlow.",
    "rest": "Learn REST API design and create APIs with Flask or FastAPI.",
    "django": "Build a Django project and learn its request/response lifecycle.",
    "fastapi": "Build a FastAPI service and learn to serve APIs with automatic docs.",
    "postgresql": "Practice database design and SQL queries with PostgreSQL.",
    "mysql": "Practice SQL and database tuning within MySQL.",
    "api": "Build RESTful APIs with proper versioning and error handling.",
    "microservices": "Learn microservice architecture patterns and service communication.",
    "jenkins": "Explore CI/CD pipelines with Jenkins or GitHub Actions.",
}


def free_analyze_resume(resume_text, user_goal):
    text = resume_text.lower()
    goal = user_goal.lower()

    selected_skills = []
    for role, skills in ROLE_SKILLS.items():
        if role in goal:
            selected_skills = skills
            break
    if not selected_skills:
        selected_skills = DEFAULT_SKILLS

    found = []
    for skill in selected_skills:
        if skill in text:
            found.append(skill)

    if not found:
        for term in goal.split():
            if term in text and term not in found:
                found.append(term)

    missing = [skill for skill in selected_skills if skill not in found]
    if not missing and found:
        missing = [skill for skill in selected_skills if skill not in found][:4]
    if not found:
        missing = selected_skills[:4]

    sentences = [s.strip() for s in resume_text.replace("\n", " ").split(".") if s.strip()]
    matched_sentences = []
    for skill in found[:4]:
        for sentence in sentences:
            if skill in sentence.lower() and sentence not in matched_sentences:
                matched_sentences.append(sentence)
                break

    strengths = []
    if found:
        strengths.append(f"You have demonstrated skills in {', '.join(found[:4])}.")
    if 'experience' in text:
        strengths.append("The resume mentions experience clearly.")
    if 'project' in text:
        strengths.append("There is some mention of project work, which is useful for technical roles.")

    areas_for_improvement = []
    if missing:
        areas_for_improvement.append(f"You should add or strengthen {', '.join(missing[:4])}.")
    if len(sentences) < 3:
        areas_for_improvement.append("Try adding more detail about your accomplishments or responsibilities.")
    if 'year' not in text and 'experience' in text:
        areas_for_improvement.append("Quantify your experience with years, duration, or project counts.")

    summary_parts = []
    if found:
        summary_parts.append(f"Your resume shows relevant experience in {', '.join(found[:3])}.")
    if missing:
        summary_parts.append(f"To align better with {user_goal}, focus on {', '.join(missing[:3])}.")
    if not found:
        summary_parts.append("The resume lacks many of the most important keywords for this role.")

    recommendations = []
    if found:
        recommendations.append("Highlight measurable achievements for the skills you already have.")
    if missing:
        recommendations.append("Add projects or experience items that demonstrate the missing skills.")
    recommendations.append("Use clear sections like Experience, Skills, and Projects.")
    recommendations.append("Keep bullet points concise and results-focused.")

    roadmap = []
    for skill in missing[:4]:
        roadmap.append({
            "skill": skill,
            "advice": ROADMAP_TEMPLATES.get(skill, f"Learn more about {skill} through hands-on practice.")
        })

    return {
        "role": user_goal,
        "summary": " ".join(summary_parts),
        "strengths": strengths,
        "areas_for_improvement": areas_for_improvement,
        "skills": found,
        "missing_skills": missing,
        "matched_sentences": matched_sentences,
        "roadmap": roadmap,
        "recommendations": recommendations,
        "interview_questions": [
            f"Explain how you used {found[0]} in a project." if found else f"Describe your experience related to {user_goal}.",
            f"How would you prepare to learn {missing[0]} for this role?" if missing else "What project are you most proud of?",
            f"What steps would you take to improve your performance as a {user_goal}?"
        ],
        "note": "Free local analysis based on keyword matching."
    }

def analyze_resume(resume_text,user_goal):
    if client is None:
        return free_analyze_resume(resume_text, user_goal)
    prompt=f"""
you are a senior software engineer and hiring manager.

Evaluate the resume based on the user,s goal.

User goal: "{user_goal}"

STRICT RULES:
-Extractonly relevant skills for the user goal.
-Remove irrelevant tools [excel for backend,etc]
-Identify real gaps
-Generate roadmap only for missing fields
-make output DIFFERENT based on the goal

Return only JSON:
{{
"skills":[],
"missing_skills":[],
"roadmap":[],
"interview_questions":[]

}}
Resume:
{resume_text}
"""
    try:
        response=client.chat.completions.create(
            model="gpt-4.1-mini",
            temperature=0.3,
            messages=[{"role":"system","content":"you are a strict hiring manager"},
                      {"role":"user","content":prompt}
                      ]
    
        )

        content=response.choices[0].message.content.strip()

        start=content.find("{")
        end=content.rfind("}")+1

        return json.loads(content[start:end])
    except Exception as e:
        error_text = str(e).lower()
        if "quota" in error_text or "invalid_api_key" in error_text or "401" in error_text:
            return free_analyze_resume(resume_text, user_goal)
        return{
            "skills":[],
            "missing_skills":[],
            "roadmap":[],
            "interview_questions":[],
            "error":str(e)
        }

