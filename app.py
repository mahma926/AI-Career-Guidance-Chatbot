import json
import os
import re
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai

load_dotenv()
app = Flask(__name__)

# Rule-based recommendations remain available if Gemini is not configured or unreachable.
CAREERS = {
    "Software Developer": {"keywords": ["python", "java", "c++", "coding", "programming", "software", "algorithms"], "description": "Build software, applications and technical solutions.", "skills": ["Python, Java or C++", "Data structures and algorithms", "Git and GitHub", "SQL and APIs"], "roadmap": ["Choose a programming language", "Practise data structures and algorithms", "Build two small applications", "Learn Git, SQL and APIs"]},
    "Web Developer": {"keywords": ["html", "css", "javascript", "react", "node.js", "website", "web development", "frontend", "backend", "full stack"], "description": "Build interactive websites and web applications.", "skills": ["HTML and CSS", "JavaScript", "React", "Backend and databases"], "roadmap": ["Learn HTML and CSS", "Practise JavaScript", "Build with React and a backend", "Deploy a portfolio website"]},
    "Mobile App Developer": {"keywords": ["android", "ios", "flutter", "kotlin", "swift", "mobile app"], "description": "Create applications for phones and tablets.", "skills": ["Kotlin, Swift or Flutter", "UI design", "APIs and databases", "App testing"], "roadmap": ["Choose Android, iOS or cross-platform", "Learn its language or framework", "Build a small app", "Test and document it"]},
    "Game Developer": {"keywords": ["game development", "gaming", "unity", "unreal engine", "game design"], "description": "Create interactive games and game systems.", "skills": ["C# or C++", "Unity or Unreal", "3D and maths basics", "Debugging"], "roadmap": ["Learn C# or C++", "Choose a game engine", "Create a small 2D game", "Build a playable portfolio project"]},
    "Data Analyst": {"keywords": ["data analysis", "data analyst", "excel", "statistics", "power bi", "tableau", "sql", "dashboard", "visualization", "visualisation"], "description": "Find patterns in data and communicate useful insights.", "skills": ["Excel", "SQL", "Statistics", "Power BI or Tableau", "Python basics"], "roadmap": ["Learn Excel and statistics", "Practise SQL", "Create a dashboard", "Build projects with real datasets"]},
    "Data Scientist": {"keywords": ["data science", "data scientist", "pandas", "numpy", "predictive analytics", "machine learning"], "description": "Use statistics and programming to understand data and make predictions.", "skills": ["Python", "Statistics and probability", "Pandas and NumPy", "Data visualisation", "Machine learning"], "roadmap": ["Strengthen Python and statistics", "Learn Pandas and NumPy", "Explore datasets", "Build and evaluate a predictive model"]},
    "AI / Machine Learning Engineer": {"keywords": ["artificial intelligence", "machine learning", "deep learning", "neural network", "tensorflow", "pytorch", "generative ai", " ai "], "description": "Build systems that learn patterns, generate content or make predictions.", "skills": ["Python", "Statistics and linear algebra", "Pandas and NumPy", "Scikit-learn or PyTorch", "Model evaluation"], "roadmap": ["Learn Python and data handling", "Study statistics and linear algebra", "Train models", "Build and evaluate an AI project"]},
    "NLP Engineer": {"keywords": ["natural language processing", "nlp", "chatbot", "language model", "large language model", "sentiment analysis", "text processing", "speech recognition"], "description": "Help computers understand and generate human language.", "skills": ["Python", "Text processing", "NLP concepts", "Machine learning", "Transformers"], "roadmap": ["Learn Python and ML basics", "Practise text cleaning", "Build a chatbot or sentiment analyser", "Explore transformer models"]},
    "Cybersecurity Analyst": {"keywords": ["cybersecurity", "cyber security", "ethical hacking", "penetration testing", "information security", "network security", "digital forensics"], "description": "Identify security risks and help protect digital systems.", "skills": ["Networking", "Linux", "Security principles", "Python or Bash", "Legal lab practice"], "roadmap": ["Learn networking and Linux", "Study security fundamentals", "Practise in authorised labs", "Document a security project"]},
    "Network Engineer": {"keywords": ["networking", "computer network", "network engineer", "ccna", "routing", "switching", "tcp/ip"], "description": "Design, maintain and troubleshoot computer networks.", "skills": ["Networking", "TCP/IP", "Routing and switching", "Troubleshooting"], "roadmap": ["Study networking", "Practise IP addressing", "Use network simulation labs", "Prepare for an entry-level certification"]},
    "Cloud Engineer": {"keywords": ["cloud computing", "aws", "azure", "google cloud", "cloud engineer"], "description": "Deploy and manage applications and infrastructure in the cloud.", "skills": ["Linux", "Networking", "AWS, Azure or Google Cloud", "Security and monitoring"], "roadmap": ["Learn Linux and networking", "Choose a cloud platform", "Deploy a web app", "Practise security and monitoring"]},
    "DevOps Engineer": {"keywords": ["devops", "docker", "kubernetes", "ci/cd", "jenkins", "deployment"], "description": "Automate software delivery and manage reliable infrastructure.", "skills": ["Linux and scripting", "Git", "Docker", "CI/CD", "Cloud basics"], "roadmap": ["Learn Linux and Git", "Use Docker", "Create a CI/CD pipeline", "Explore cloud deployment"]},
    "UI/UX Designer": {"keywords": ["ui/ux", "ui ux", "ui design", "ux design", "figma", "user experience", "user interface", "wireframe", "graphic design"], "description": "Design useful, accessible and attractive digital experiences.", "skills": ["User research", "Wireframing", "Figma", "Prototyping", "Usability testing"], "roadmap": ["Study design principles", "Learn Figma", "Redesign an app screen", "Create a portfolio case study"]},
    "Digital Marketer": {"keywords": ["digital marketing", "marketing", "seo", "social media", "content creation", "advertising", "google ads"], "description": "Help organisations reach audiences through digital channels.", "skills": ["Content writing", "SEO", "Social media strategy", "Campaign analytics"], "roadmap": ["Learn marketing fundamentals", "Create a content calendar", "Study SEO and metrics", "Analyse a sample campaign"]},
    "Business Analyst": {"keywords": ["business analyst", "business analysis", "business process", "requirements", "stakeholder", "problem solving"], "description": "Understand business problems and translate them into practical solutions.", "skills": ["Communication", "Excel and SQL", "Process mapping", "Requirements analysis"], "roadmap": ["Learn business analysis", "Document requirements", "Learn Excel and SQL", "Create a sample case study"]},
    "Finance Analyst": {"keywords": ["accounting", "finance", "financial analysis", "taxation", "auditing", "commerce", "tally", "investment banking"], "description": "Analyse financial records, budgets and business performance.", "skills": ["Accounting", "Excel", "Financial statements", "Financial modelling"], "roadmap": ["Strengthen accounting", "Practise Excel", "Study financial statements", "Complete a sample financial analysis"]},
    "Robotics Engineer": {"keywords": ["robotics", "robot", "arduino", "raspberry pi", "embedded systems", "iot", "internet of things"], "description": "Combine programming and electronics to build intelligent physical systems.", "skills": ["C/C++ or Python", "Electronics", "Sensors and microcontrollers", "Control systems"], "roadmap": ["Learn programming and electronics", "Experiment with Arduino", "Build a sensor prototype", "Document and improve it"]},
    "Statistician": {"keywords": ["statistics", "mathematics", "maths", "probability", "statistical analysis", "research"], "description": "Use mathematical and statistical methods to interpret evidence.", "skills": ["Probability", "Statistical methods", "Excel or R", "Python or SQL"], "roadmap": ["Strengthen probability", "Analyse datasets", "Learn R or Python", "Complete a research project"]},
    "Teacher / Technical Trainer": {"keywords": ["teaching", "teacher", "training", "trainer", "education", "mentoring"], "description": "Explain concepts and help other people learn.", "skills": ["Subject knowledge", "Communication", "Lesson planning", "Presentation"], "roadmap": ["Choose a subject", "Practise explaining topics", "Prepare sample lessons", "Gain tutoring or workshop experience"]},
}

SYSTEM_PROMPT = """You are CareerCompass, a careful student career-guidance assistant. Reply in the same language as the student where practical. Give supportive, realistic, non-judgmental educational guidance. Ask a short clarifying question if their interests are unclear. Do not claim a career is guaranteed or infer aptitude from one message. Do not invent salaries, job guarantees, or qualifications. Mention that suggestions are exploratory. Return ONLY valid JSON with this exact structure: {\"text\":\"brief helpful reply\",\"careers\":[{\"name\":\"career title\",\"description\":\"why it may fit\",\"matched\":[\"interest\"],\"skills\":[\"skill 1\",\"skill 2\"],\"roadmap\":[\"step 1\",\"step 2\"]}]}. Use 0 to 3 career suggestions. Keep each skills and roadmap list to 3-5 items. If the user asks unrelated questions, respond politely and guide them back to career exploration."""


def normalise(value):
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9+#./ -]", " ", value)
    return re.sub(r"\s+", " ", value)


def rule_based_reply(message):
    text = " " + normalise(message) + " "
    if re.fullmatch(r"(hi|hello|hey|namaste|good morning|good afternoon|good evening)[!. ]*", text.strip()):
        return {"text": "Hello! I’m your Career Guidance Assistant. Tell me your favourite subjects, interests, skills or course, and I’ll suggest possible career paths.", "careers": []}
    scores = []
    for name, info in CAREERS.items():
        matched = [kw for kw in info["keywords"] if (" " + normalise(kw) + " ") in text]
        if matched:
            scores.append((len(matched), name, matched, info))
    scores.sort(reverse=True, key=lambda row: row[0])
    careers = [{"name": n, "description": i["description"], "matched": m, "skills": i["skills"], "roadmap": i["roadmap"]} for _, n, m, i in scores[:3]]
    if careers:
        names = ", ".join(c["name"] for c in careers)
        return {"text": f"Based on the interests and skills in your message, these paths may be worth exploring: {names}. Here are some skills and learning steps. These are exploratory suggestions, not a final career decision.", "careers": careers}
    return {"text": "I’m not finding a clear match yet. Tell me your course and 2–3 interests or skills. For example: ‘I study MCA and like Python and SQL’ or ‘I enjoy maths and statistics’.", "careers": []}


def extract_json(text):
    text = (text or "").strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.IGNORECASE)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("Gemini did not return JSON")
    return json.loads(text[start:end + 1])


def gemini_reply(message, history=None):
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None, "missing_key"
    try:
        client = genai.Client(api_key=api_key)
        # Include a short, validated conversation history so follow-up questions
        # such as "what should I learn next?" have context.
        transcript = []
        for item in (history or [])[-12:]:
            if not isinstance(item, dict):
                continue
            role = "Student" if item.get("role") == "user" else "CareerCompass"
            content = str(item.get("text", "")).strip()[:1200]
            if content:
                transcript.append(f"{role}: {content}")
        conversation = "\n".join(transcript)
        prompt = (
            f"{SYSTEM_PROMPT}\n\n"
            "Use the conversation history to understand follow-up questions. "
            "Answer the student's latest message directly, with a clear explanation, "
            "practical next steps, and relevant career suggestions. Avoid generic replies.\n\n"
            f"Recent conversation:\n{conversation}\n\n"
            f"Latest student message: {message}"
        )
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            contents=prompt,
            config={"temperature": 0.3, "response_mime_type": "application/json"},
        )
        data = extract_json(response.text)
        reply_text = str(data.get("text", "")).strip()
        raw_careers = data.get("careers", [])
        if not reply_text or not isinstance(raw_careers, list):
            raise ValueError("Unexpected Gemini response format")
        careers = []
        for item in raw_careers[:3]:
            if not isinstance(item, dict) or not str(item.get("name", "")).strip():
                continue
            careers.append({
                "name": str(item.get("name", "Career option"))[:100],
                "description": str(item.get("description", "A possible path to explore."))[:500],
                "matched": [str(x)[:80] for x in item.get("matched", [])[:6]],
                "skills": [str(x)[:120] for x in item.get("skills", [])[:6]],
                "roadmap": [str(x)[:180] for x in item.get("roadmap", [])[:6]],
            })
        return {"text": reply_text, "careers": careers}, None
    except Exception as exc:
        app.logger.warning("Gemini request failed; using local fallback: %s", exc)
        return None, "api_error"


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({"status": "ok", "gemini_configured": bool(os.getenv("GEMINI_API_KEY", "").strip())})


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()
    if not message:
        return jsonify({"error": "Please type a message first."}), 400
    if len(message) > 1000:
        return jsonify({"error": "Please keep your message under 1000 characters."}), 400

    history = data.get("history", [])
    if not isinstance(history, list):
        history = []
    result, status = gemini_reply(message, history)
    if result is not None:
        result["mode"] = "gemini"
    else:
        result = rule_based_reply(message)
        result["mode"] = "fallback"
        if status == "missing_key":
            result["text"] += " (Gemini API key is not configured yet, so local career matching is being used.)"
        elif status == "api_error":
            result["text"] += " (Gemini is temporarily unavailable, so local career matching is being used.)"
    return jsonify({"reply": result})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
