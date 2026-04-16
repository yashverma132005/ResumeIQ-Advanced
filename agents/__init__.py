"""
ResumeIQ Multi-Agent Architecture
==================================
4 specialized agents that work together to analyze resumes:
  1. Parsing Agent   – extracts structured data from resume files
  2. ATS Agent       – evaluates ATS compatibility and formatting
  3. JD Agent        – matches resume against job descriptions
  4. Advisor Agent   – generates AI-powered career advice via Gemini
"""

from .parsing_agent import ParsingAgent
from .ats_agent import ATSAgent
from .jd_agent import JDAgent
from .advisor_agent import AdvisorAgent


def run_all_agents(file, role, jd_text, role_skills):
    """
    Orchestrates all 4 agents in sequence.
    Returns a unified result dict compatible with the existing template.
    """
    # Agent 1: Parse resume
    parser = ParsingAgent()
    parsed = parser.run(file)

    resume_text = parsed["raw_text"]
    file_ext = file.filename.split(".")[-1].lower()

    # Agent 2: ATS scoring
    ats_agent = ATSAgent()
    ats_result = ats_agent.run(resume_text, file_ext, parsed)

    # Agent 3: JD matching
    jd_agent = JDAgent()
    jd_result = jd_agent.run(resume_text, jd_text, parsed)

    # Skills analysis (uses role data)
    role_data = role_skills.get(role, {})
    all_skills = role_data.get("core", []) + role_data.get("tools", []) + role_data.get("bonus", [])
    detected, missing, core_detected, core_missing = parser.analyze_skills(resume_text, role_data)

    # Composite score
    score = ats_agent.calculate_composite_score(
        resume_text, detected, all_skills,
        ats_result["score"], jd_result["score"],
        parsed
    )

    # Agent 4: AI Career Advisor
    advisor = AdvisorAgent()
    ai_insights = advisor.run(
        resume_text, role, missing,
        jd_text, parsed, ats_result, jd_result
    )

    return {
        "score": score,
        "role": role,
        "word_count": parsed["word_count"],
        "detected": detected,
        "missing": missing,
        "core_detected": core_detected,
        "core_missing": core_missing,
        "ats_score": ats_result["score"],
        "ats_warnings": ats_result["warnings"],
        "ats_info": ats_result["info"],
        "jd_score": jd_result["score"],
        "jd_matched": jd_result["matched"],
        "jd_missing": jd_result["missing"],
        "sections_found": parsed["sections_found"],
        "sections_missing": parsed["sections_missing"],
        "ai_insights": ai_insights,
    }
