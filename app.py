from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
import os
import requests

# Load environment variables
load_dotenv()

app = Flask(__name__)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# ---------------- HELPER FUNCTION ----------------
def call_groq(prompt):
    try:
        if not GROQ_API_KEY:
            return {"response": "❌ GROQ API key is missing."}

        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7
        }

        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()

        data = response.json()
        return {
            "response": data["choices"][0]["message"]["content"]
        }

    except Exception as e:
        return {
            "response": f"⚠️ AI service error. Please try again.\n\n{str(e)}"
        }

# ---------------- ROUTES ----------------
@app.route("/")
def home():
    return render_template("index.html")

# ---------- MARKETING CAMPAIGN ----------
@app.route("/generate-campaign", methods=["POST"])
def generate_campaign():
    data = request.json

    prompt = f"""
    Create a marketing campaign for:
    Product: {data.get("product")}
    Target Audience: {data.get("audience")}
    Platform: {data.get("platform")}

    Include:
    - Campaign idea
    - Ad copy
    - Call to action
    """

    result = call_groq(prompt)
    return jsonify(result)

# ---------- SALES PITCH ----------
@app.route("/generate-pitch", methods=["POST"])
def generate_pitch():
    data = request.json

    prompt = f"""
    Create a persuasive sales pitch for:
    Product: {data.get("product")}
    Customer Type: {data.get("customer_type")}
    Pain Point: {data.get("pain_point")}

    Include:
    - Hook
    - Value proposition
    - CTA
    """

    result = call_groq(prompt)
    return jsonify(result)

# ---------- LEAD SCORING ----------
@app.route("/lead-score", methods=["POST"])
def lead_score():
    data = request.json

    score = 0

    if data.get("urgency") == "High":
        score += 40
    elif data.get("urgency") == "Medium":
        score += 25
    else:
        score += 10

    if "decision" in data.get("authority", "").lower():
        score += 30
    else:
        score += 15

    if "$" in data.get("budget", "") or "₹" in data.get("budget", ""):
        score += 20
    else:
        score += 10

    if score >= 80:
        category = "Hot"
        probability = "80–90%"
    elif score >= 50:
        category = "Warm"
        probability = "50–70%"
    else:
        category = "Cold"
        probability = "20–40%"

    return jsonify({
        "score": score,
        "category": category,
        "probability": probability,
        "reasoning": f"{data.get('name')} has {data.get('urgency')} urgency and authority {data.get('authority')}."
    })

# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)
