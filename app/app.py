from flask import Flask, render_template, request, jsonify
import os

app = Flask(__name__)

QUESTIONS = [
    {
        "id": 1,
        "question": "Which Azure service provides managed Kubernetes?",
        "options": ["Azure App Service", "Azure Kubernetes Service", "Azure Functions", "Azure Blob Storage"],
        "answer": 1
    },
    {
        "id": 2,
        "question": "Which Kubernetes object manages a set of identical Pods?",
        "options": ["Service", "ConfigMap", "Deployment", "Ingress"],
        "answer": 2
    },
    {
        "id": 3,
        "question": "Which Docker command builds an image?",
        "options": ["docker run", "docker build", "docker push", "docker pull"],
        "answer": 1
    },
    {
        "id": 4,
        "question": "Which Kubernetes Service type can request an external Azure Load Balancer?",
        "options": ["ClusterIP", "NodePort", "ExternalName", "LoadBalancer"],
        "answer": 3
    },
    {
        "id": 5,
        "question": "What is the smallest deployable unit in Kubernetes?",
        "options": ["Pod", "Node", "Cluster", "Namespace"],
        "answer": 0
    }
]

@app.get("/")
def home():
    public_name = os.getenv("PORTAL_NAME", "CloudSkills Exam Portal")
    return render_template("index.html", questions=QUESTIONS, portal_name=public_name)

@app.get("/health")
def health():
    return jsonify(status="healthy"), 200

@app.get("/api/info")
def info():
    return jsonify(
        application="Online Exam Portal",
        platform="Azure Kubernetes Service",
        hostname=os.getenv("HOSTNAME", "local"),
        version=os.getenv("APP_VERSION", "1.0.0")
    )

@app.post("/submit")
def submit():
    answers = request.get_json(silent=True) or {}
    score = 0
    results = []
    for q in QUESTIONS:
        selected = answers.get(str(q["id"]))
        correct = selected == q["answer"]
        score += int(correct)
        results.append({"question_id": q["id"], "correct": correct, "correct_option": q["answer"]})
    return jsonify(score=score, total=len(QUESTIONS), percentage=round(score / len(QUESTIONS) * 100), results=results)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "3000")))

