"""
Agent 4 — AI Career Advisor Agent
Generates intelligent feedback using Gemini API.
Produces critical fixes, quick wins, rewritten bullet examples,
and a personalized 3-month roadmap.
"""

import os
import re
import json
import google.generativeai as genai


class AdvisorAgent:
    """Generates AI-powered career advice using context from all other agents."""

    def run(self, resume_text, role, missing_skills, jd_text="",
            parsed_data=None, ats_result=None, jd_result=None):
        """
        Generate comprehensive AI feedback.
        Returns dict matching the expected template structure, or None on error.
        """
        try:
            genai.configure(api_key=os.environ.get("GEMINI_API_KEY", ""))
            model = genai.GenerativeModel("gemini-1.5-flash")

            prompt = self._build_prompt(
                resume_text, role, missing_skills, jd_text,
                parsed_data, ats_result, jd_result
            )

            response = model.generate_content(prompt)
            raw = response.text.strip()
            raw = re.sub(r"```json|```", "", raw).strip()
            return json.loads(raw)

        except Exception as e:
            print(f"AI Advisor Agent error: {e}")
            return None

    def _build_prompt(self, resume_text, role, missing_skills, jd_text,
                      parsed_data, ats_result, jd_result):
        """Build an enhanced prompt with structured context from all agents."""

        # Context from parsing agent
        sections_context = ""
        if parsed_data:
            found = parsed_data.get("sections_found", [])
            missing_sec = parsed_data.get("sections_missing", [])
            bullet_count = parsed_data.get("bullet_count", 0)
            word_count = parsed_data.get("word_count", 0)
            sections_context = f"""
Resume Metrics:
- Word count: {word_count}
- Bullet points: {bullet_count}
- Sections found: {', '.join(found) if found else 'none'}
- Sections missing: {', '.join(missing_sec) if missing_sec else 'all present'}
- Has LinkedIn: {parsed_data.get('contact_info', {}).get('has_linkedin', False)}
- Has GitHub: {parsed_data.get('contact_info', {}).get('has_github', False)}"""

        # Context from ATS agent
        ats_context = ""
        if ats_result:
            ats_context = f"""
ATS Score: {ats_result.get('score', 'N/A')}%
ATS Issues: {'; '.join(ats_result.get('warnings', [])[:4])}"""

        # Context from JD agent
        jd_context = ""
        if jd_result and jd_result.get("score") is not None:
            jd_context = f"""
JD Match Score: {jd_result.get('score', 'N/A')}%
Matched Keywords: {', '.join(jd_result.get('matched', [])[:10])}
Missing Keywords: {', '.join(jd_result.get('missing', [])[:8])}"""

        jd_note = f"\nJob Description provided:\n{jd_text[:800]}" if jd_text else ""

        return f"""You are an expert resume coach and career advisor. Analyze this resume for a {role} role.

Resume (first 2000 chars):
{resume_text[:2000]}

Missing skills for this role: {', '.join(missing_skills[:10])}
{sections_context}
{ats_context}
{jd_context}
{jd_note}

Based on ALL the above data, return a JSON object with these exact keys:
{{
  "headline_feedback": "One sentence on the resume's biggest strength or most critical issue",
  "critical_fixes": ["fix1", "fix2", "fix3"],
  "quick_wins": ["win1", "win2", "win3"],
  "roadmap": [
    {{"week": "Week 1-2", "title": "Foundation fixes", "tasks": ["task1", "task2"]}},
    {{"week": "Week 3-4", "title": "Skill building", "tasks": ["task1", "task2"]}},
    {{"week": "Month 2", "title": "Portfolio & projects", "tasks": ["task1", "task2"]}},
    {{"week": "Month 3", "title": "Application ready", "tasks": ["task1", "task2"]}}
  ],
  "rewrite_tip": "One specific bullet point rewrite example showing before/after with a number metric",
  "interview_angle": "One unique talking point this candidate can highlight"
}}

Important guidelines:
- Make critical_fixes specific and actionable based on the ATS issues and missing sections
- Make quick_wins immediately doable within a day
- Make the roadmap personalized to the candidate's current skill gaps
- The rewrite_tip should transform a generic statement into a quantified achievement
- Return only valid JSON, no markdown formatting."""
