from flask import Flask, render_template, request, session
import json, os, re

app = Flask(__name__)
app.secret_key = "bharat_assist_secret"   # must be after app = Flask()



# ----------------------------------------------------
# LOAD JSON WITH ABSOLUTE PATH
# ----------------------------------------------------
BASE = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE, "data", "schemes.json")

with open(DATA_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)


# ----------------------------------------------------
# HOME PAGE
# ----------------------------------------------------
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/scheme_finder")
def scheme_finder():
    return render_template("scheme_finder.html")


@app.route("/skill_matcher")
def skill_matcher():
    return render_template("skill_matcher.html")


@app.route("/chatbot", methods=["GET", "POST"])
def chatbot():
    if "history" not in session:
        session["history"] = []

    reply = None
    matched_schemes = []
    matched_skills = []
    suggestions = []

    if request.method == "POST":
        query = request.form["query"].strip()
        q = query.lower()

        # 1) Greeting / help
        if any(w in q for w in ["hi", "hello", "hey"]):
            reply = ("Namaste! I’m your Bharat Assist chatbot. "
                     "You can ask things like:\n"
                     "• student scholarship schemes\n"
                     "• farmer loan waiver\n"
                     "• skill training for computer / driving\n"
                     "• what documents are needed for PM Kisan?")
            suggestions = [
                "Student scholarship schemes",
                "Farmer schemes in Tamil Nadu",
                "Skill training for coding",
                "Health insurance government scheme"
            ]

        # 2) Scheme-related question
        elif "scheme" in q or "yojana" in q or "scholar" in q or "farmer" in q or "kisan" in q:
            matched_schemes = search_schemes(q)
            if matched_schemes:
                reply = "Here are some government schemes that closely match your question:"
            else:
                reply = "I couldn’t find an exact scheme match. Try mentioning state / occupation, like 'student scheme Tamil Nadu'."


        # 3) Skill / job related
        elif "skill" in q or "course" in q or "training" in q or "job" in q:
            matched_skills = search_skills(q)
            if matched_skills:
                reply = "These skill / training programs might be useful for you:"
            else:
                reply = "I couldn’t find a perfect skill program. Try telling me your skills like 'typing, computer, driving'."

        # 4) Document related
        elif "document" in q or "docs" in q or "aadhar" in q or "aadhaar" in q:
            reply = ("Most schemes require basic documents like Aadhaar, bank passbook, photo, income certificate and address proof. "
                     "If you tell me the scheme name, I can list the exact documents and steps for you.")

        # 5) Fallback
        else:
            reply = ("I didn’t fully understand that, but I can help with:\n"
                     "• government schemes\n"
                     "• required documents\n"
                     "• skill / training programs\n"
                     "• loans and scholarships.\n"
                     "Try asking: 'student scholarship scheme' or 'farmer loan Tamil Nadu'.")

        # save to history
        session["history"].append({"user": query, "bot": reply})
        session.modified = True

    history = session.get("history", [])
    return render_template(
        "chatbot.html",
        history=history,
        reply=reply,
        schemes=matched_schemes,
        skills=matched_skills,
        suggestions=suggestions
    )
def all_schemes_list():
    return (
        data["central"]
        + data.get("tamil_nadu", [])
        + data.get("kerala", []) 
        + data.get("delhi", [])
        + data.get("bihar", [])
    )

def search_schemes(query, max_results=3):
    keywords = [w for w in re.findall(r"\w+", query.lower()) if len(w) > 3]
    state_words = ["tamil", "kerala", "delhi", "bihar"]

    schemes = all_schemes_list()
    scored = []

    for s in schemes:
        text = (s["name"] + " " + json.dumps(s.get("criteria", {}))).lower()
        score = 0

        for kw in keywords:
            if kw in text:
                score += 2

        # small boost if occupation word clearly appears
        if "student" in query and "student" in text:
            score += 4
        if "farmer" in query and "farmer" in text:
            score += 4
        if "loan" in query and "loan" in text:
            score += 3

        if score > 0:
            scored.append((score, s))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [s for _, s in scored[:max_results]]


def search_skills(query, max_results=3):
    keywords = [w for w in re.findall(r"\w+", query.lower()) if len(w) > 3]
    programs = data.get("skills", [])
    scored = []

    for p in programs:
        text = (p["name"] + " " + " ".join(p.get("skills", []))).lower()
        score = 0

        for kw in keywords:
            if kw in text:
                score += 2

        if "job" in query:
            score += 1

        if score > 0:
            scored.append((score, p))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [p for _, p in scored[:max_results]]
# ----------------------------------------------------
# PRIORITY SCORE FUNCTION
# ----------------------------------------------------
def calculate_priority(user, scheme):
    score = 100
    c = scheme.get("criteria", {})

    # Age
    if "min_age" in c and user["age"] < c["min_age"]:
        score -= 40
    if "max_age" in c and user["age"] > c["max_age"]:
        score -= 40

    # Income
    if "max_income" in c and user["income"] > c["max_income"]:
        score -= 30

    # Gender
    if "gender" in c and user["gender"] != c["gender"]:
        score -= 20

    # Caste Category
    if "category" in c and user["category"] != c["category"]:
        score -= 15

    # Occupation
    if "occupation" in c and user["occupation"] != c["occupation"]:
        score -= 35

    # Disability
    if "min_disability" in c and user["disability"] < c["min_disability"]:
        score -= 20

    return max(5, score)

# ----------------------------------------------------
# DOCUMENT ADVISOR
# ----------------------------------------------------
def document_advisor(required_docs, user_docs):
    missing = []
    suggestions = []

    for doc in required_docs:
        if doc.lower() not in user_docs:
            missing.append(doc)

            if "income" in doc.lower():
                suggestions.append(f"{doc}: Apply at your Taluk Office / e-Sevai / CSC.")
            elif "aadhaar" in doc.lower():
                suggestions.append("Aadhaar: Visit your nearest Aadhaar Enrollment Center.")
            elif "address" in doc.lower():
                suggestions.append("Address Proof: Use EB bill / Ration Card / Rental Agreement.")
            elif "bank" in doc.lower():
                suggestions.append("Bank Passbook: Visit your bank branch.")
            elif "land" in doc.lower():
                suggestions.append("Land Document: Obtain from Taluk Office.")
            elif "photo" in doc.lower():
                suggestions.append("Photo: Passport-size photo required.")
            else:
                suggestions.append(f"{doc}: Visit nearest government office.")

    return missing, suggestions


# ----------------------------------------------------
# SCHEME PREDICT (WITH DOCUMENT CHECKER)
# ----------------------------------------------------
@app.route("/scheme_predict", methods=["POST"])
def scheme_predict():

    user_docs_raw = request.form.get("user_docs", "").lower()
    user_docs = [d.strip() for d in user_docs_raw.split(",") if d.strip()]

    user = {
        "age": int(request.form["age"]),
        "gender": request.form["gender"],
        "income": int(request.form["income"]),
        "category": request.form["category"],
        "state": request.form["state"],
        "occupation": request.form["occupation"],
        "disability": int(request.form["disability"]) if request.form["disability"] else 0
    }

    results = []
    missing_docs = {}
    suggestions = {}

    # Central Schemes
    for s in data["central"]:
        score = calculate_priority(user, s)
        if score > 20:
            s["score"] = score
            results.append(s)

            req = s.get("documents", [])
            miss, sugg = document_advisor(req, user_docs)
            missing_docs[s["name"]] = miss
            suggestions[s["name"]] = sugg

    # State Schemes
    state_key = user["state"].lower().replace(" ", "_")

    if state_key in data:
        for s in data[state_key]:
            s["score"] = 85
            results.append(s)

            req = s.get("documents", [])
            miss, sugg = document_advisor(req, user_docs)
            missing_docs[s["name"]] = miss
            suggestions[s["name"]] = sugg

    return render_template(
        "result.html",
        results=results,
        missing_docs=missing_docs,
        suggestions=suggestions
    )


# ----------------------------------------------------
# SKILL MATCHER (FIXED — NO DUPLICATION)
# ----------------------------------------------------
@app.route("/skill_match", methods=["POST"])
def skill_match():

    skills = [s.strip() for s in request.form["skills"].lower().split(",")]
    education = request.form["education"]
    interests = request.form["interests"].lower()
    income = int(request.form["income"])

    results = []
    missing_docs = {}
    suggestions = {}

    for program in data["skills"]:
        score = 0
        match = False

        if any(s in program["skills"] for s in skills):
            score += 40
            match = True

        if education in program["education"]:
            score += 20
            match = True

        if any(word in program["name"].lower() for word in interests.split()):
            score += 10

        if income < 300000:
            score += 10

        if match and score >= 30:
            program["score"] = score
            results.append(program)

        missing_docs[program["name"]] = []
        suggestions[program["name"]] = []

    # AI Career Recommendation
    career = None
    if "python" in skills or "sql" in skills or "computer" in skills:
        career = {
            "path": "Data Analyst → Data Engineer → ML Engineer",
            "programs": ["PMKVY Data Technician", "NIELIT Python Programming"],
            "next_skills": ["Power BI", "Advanced Excel", "Cloud Basics"],
            "jobs": ["Junior Analyst", "Data Entry Operator", "Support Engineer"]
        }
    elif "driving" in skills:
        career = {
            "path": "Driver → Transport Operator → Logistics Manager",
            "programs": ["PMKVY Driving Training"],
            "next_skills": ["GPS Handling", "Vehicle Maintenance"],
            "jobs": ["Driver", "Field Assistant"]
        }
    elif "tailoring" in skills:
        career = {
            "path": "Tailor → Designer → Boutique Owner",
            "programs": ["PMKVY Sewing Machine Operator"],
            "next_skills": ["Embroidery", "Fashion Design Basics"],
            "jobs": ["Tailor", "Designer Assistant"]
        }
    elif "farming" in skills:
        career = {
            "path": "Farm Worker → Agri Technician → Agri Entrepreneur",
            "programs": ["KVK Agriculture Training"],
            "next_skills": ["Soil Testing", "Organic Farming"],
            "jobs": ["Farm Supervisor", "Field Assistant"]
        }

    return render_template(
        "result.html",
        results=results,
        missing_docs=missing_docs,
        suggestions=suggestions,
        career=career
    )


# ----------------------------------------------------
# COMPARE PAGE
# ----------------------------------------------------
@app.route("/compare")
def compare():
    list_raw = request.args.get("list", "[]")
    names = json.loads(list_raw)

    selected = []
    full_list = (
        data["central"] +
        data.get("tamil_nadu", []) +
        data.get("kerala", []) +
        data.get("delhi", []) +
        data.get("bihar", [])
    )

    for s in full_list:
        if s["name"] in names:
            selected.append(s)

    return render_template("compare.html", selected=selected)


# ----------------------------------------------------
# RUN SERVER
# ----------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
