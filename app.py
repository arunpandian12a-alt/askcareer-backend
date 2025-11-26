from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # allow calls from your frontend (Live Server)

# very simple keyword-based ATS scoring
IMPORTANT_KEYWORDS = [
    "bachelor", "master", "mba", "engineering",
    "experience", "internship", "project",
    "communication", "team", "leadership",
    "sql", "python", "excel", "sales", "marketing",
    "bank", "credit", "risk", "finance"
]

@app.route("/api/score", methods=["POST"])
def score_resume():
    data = request.get_json() or {}
    text = (data.get("text") or "").lower()

    if not text.strip():
        return jsonify({
            "score": 0,
            "message": "No resume text received.",
            "suggestions": ["Paste your resume text before scoring."]
        })

    length_score = max(10, min(40, len(text) // 200))  # 10–40 points
    keyword_hits = sum(1 for w in IMPORTANT_KEYWORDS if w in text)
    keyword_score = min(40, keyword_hits * 4)          # 0–40 points

    has_bullets = ("•" in text) or ("-" in text)
    has_numbers = any(ch.isdigit() for ch in text)
    format_score = 10 if has_bullets else 0
    numbers_score = 10 if has_numbers else 0

    score = length_score + keyword_score + format_score + numbers_score
    score = max(0, min(100, score))

    suggestions = []

    if length_score < 25:
        suggestions.append("Add more details about projects, internships and responsibilities.")
    if keyword_score < 30:
        suggestions.append("Include more job-related keywords (skills, tools, industry terms).")
    if not has_bullets:
        suggestions.append("Use bullet points for achievements and responsibilities.")
    if not has_numbers:
        suggestions.append("Add numbers (%, ₹, counts) to show measurable impact.")

    if not suggestions:
        suggestions.append("Your resume looks strong. Tailor it to each job description for even better results.")

    return jsonify({
        "score": score,
        "message": "Resume scored successfully.",
        "suggestions": suggestions
    })


@app.route("/", methods=["GET"])
def home():
    return "ASKCareer AI backend running."


if __name__ == "__main__":
    app.run(debug=True, port=5000)
