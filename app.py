from flask import Flask, render_template, request, redirect, url_for, jsonify
import os

from agents import run_all_agents

app = Flask(__name__)

# ---------- ROLE SKILLS ----------
ROLE_SKILLS = {
    "frontend": {
        "core": ["html", "css", "javascript", "react", "typescript"],
        "tools": ["git", "webpack", "figma", "jest", "tailwind"],
        "bonus": ["vue", "next.js", "graphql", "accessibility", "performance optimization"]
    },
    "backend": {
        "core": ["python", "sql", "rest api", "node.js", "django"],
        "tools": ["git", "docker", "postgresql", "redis", "linux"],
        "bonus": ["flask", "fastapi", "microservices", "ci/cd", "aws"]
    },
    "fullstack": {
        "core": ["javascript", "react", "node.js", "python", "sql"],
        "tools": ["git", "docker", "html", "css", "typescript"],
        "bonus": ["graphql", "aws", "ci/cd", "redis", "next.js"]
    },
    "data": {
        "core": ["python", "sql", "pandas", "numpy", "matplotlib"],
        "tools": ["jupyter", "git", "tableau", "excel", "statistics"],
        "bonus": ["spark", "airflow", "dbt", "power bi", "scikit-learn"]
    },
    "ml": {
        "core": ["python", "tensorflow", "pytorch", "scikit-learn", "deep learning"],
        "tools": ["pandas", "numpy", "git", "jupyter", "mlflow"],
        "bonus": ["hugging face", "langchain", "docker", "aws sagemaker", "cuda"]
    },
    "devops": {
        "core": ["docker", "kubernetes", "ci/cd", "linux", "aws"],
        "tools": ["terraform", "ansible", "git", "bash", "jenkins"],
        "bonus": ["prometheus", "grafana", "helm", "istio", "azure"]
    },
    "mobile": {
        "core": ["react native", "flutter", "swift", "kotlin", "firebase"],
        "tools": ["git", "xcode", "android studio", "figma", "rest api"],
        "bonus": ["redux", "graphql", "push notifications", "app store", "jest"]
    },
    "cloud": {
        "core": ["aws", "azure", "gcp", "docker", "kubernetes"],
        "tools": ["terraform", "cloudformation", "git", "linux", "ci/cd"],
        "bonus": ["serverless", "lambda", "vpc", "iam", "microservices"]
    },
    "cybersecurity": {
        "core": ["network security", "linux", "python", "penetration testing", "cryptography"],
        "tools": ["wireshark", "nmap", "burp suite", "metasploit", "git"],
        "bonus": ["siem", "owasp", "firewall", "soc", "vulnerability assessment"]
    },
    "qa": {
        "core": ["selenium", "testing", "python", "java", "automation"],
        "tools": ["jira", "git", "postman", "jenkins", "cypress"],
        "bonus": ["api testing", "performance testing", "agile", "ci/cd", "test driven"]
    },
    "blockchain": {
        "core": ["solidity", "ethereum", "smart contracts", "web3", "javascript"],
        "tools": ["hardhat", "truffle", "metamask", "git", "node.js"],
        "bonus": ["defi", "nft", "ipfs", "rust", "hyperledger"]
    },
    "ai_nlp": {
        "core": ["python", "natural language processing", "transformers", "deep learning", "tensorflow"],
        "tools": ["hugging face", "spacy", "nltk", "pytorch", "git"],
        "bonus": ["langchain", "gpt", "bert", "rag", "vector databases"]
    },
    "embedded": {
        "core": ["c", "c++", "embedded systems", "rtos", "microcontrollers"],
        "tools": ["arduino", "raspberry pi", "keil", "git", "linux"],
        "bonus": ["iot", "fpga", "verilog", "pcb design", "mqtt"]
    },
    "gamedev": {
        "core": ["c#", "unity", "c++", "unreal engine", "game design"],
        "tools": ["blender", "git", "photoshop", "visual studio", "3d modeling"],
        "bonus": ["shader programming", "physics engine", "multiplayer", "ar/vr", "godot"]
    },
    "uiux": {
        "core": ["figma", "user research", "wireframing", "prototyping", "usability testing"],
        "tools": ["adobe xd", "sketch", "html", "css", "miro"],
        "bonus": ["design systems", "accessibility", "motion design", "interaction design", "a/b testing"]
    }
}

# ---------- ROUTES ----------
@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", result=None)

@app.route("/analyze", methods=["POST"])
def analyze():
    resume = request.files.get("resume")
    role = request.form.get("job_role")
    jd = request.form.get("jd", "")

    if not resume or not role:
        return redirect(url_for("index"))

    # Run the multi-agent pipeline
    result = run_all_agents(resume, role, jd, ROLE_SKILLS)

    return render_template("index.html", result=result)

@app.route("/builder")
def builder():
    return render_template("builder.html")

@app.route("/guide")
def guide():
    return render_template("guide.html")

if __name__ == "__main__":
    app.run(debug=True)
