"""
Agent 2 — ATS Scoring Agent
Evaluates resume quality and generates an ATS compatibility score.
Analyzes formatting, section completeness, keyword density, bullet points,
and detects problematic elements.
"""

import re

SECTION_CHECKLIST = [
    "education", "experience", "projects", "skills",
    "certifications", "achievements", "summary", "contact"
]


class ATSAgent:
    """Evaluates ATS compatibility and resume quality."""

    def run(self, resume_text, file_ext, parsed_data):
        """
        Analyze resume for ATS compatibility.
        Returns dict with score, warnings, and info.
        """
        score = 100
        warnings = []
        info = []

        # ── Format check ──
        if file_ext not in ["pdf", "docx"]:
            score -= 20
            warnings.append("Use PDF or DOCX format for best ATS compatibility.")

        # ── Special characters / icons ──
        special_icons = ["★", "●", "→", "◆", "►", "⭐", "✦", "☆", "▶", "✓", "✗"]
        icon_count = sum(resume_text.count(icon) for icon in special_icons)
        if icon_count > 5:
            score -= 12
            warnings.append(f"Heavy use of special symbols ({icon_count} found) — ATS parsers often skip these.")
        elif icon_count > 0:
            score -= 5
            warnings.append("Some special symbols/icons detected — consider using standard bullet points.")

        # ── Structure / line breaks ──
        line_count = parsed_data.get("line_count", resume_text.count("\n"))
        if line_count < 10:
            score -= 15
            warnings.append("Very few line breaks — resume may lack proper structure.")
        elif line_count < 20:
            score -= 5
            warnings.append("Limited line breaks — consider adding more whitespace for readability.")

        # ── Word count ──
        word_count = parsed_data.get("word_count", len(resume_text.split()))
        if word_count < 150:
            score -= 15
            warnings.append(f"Resume is only ~{word_count} words — aim for 400–800 words.")
        elif word_count < 250:
            score -= 10
            warnings.append(f"Resume is only ~{word_count} words — aim for 400–800 words.")
        elif word_count > 1500:
            score -= 5
            warnings.append(f"Resume is ~{word_count} words — consider trimming to under 1000 for focus.")

        # ── Section detection ──
        cleaned = self._clean(resume_text)

        if "education" not in cleaned:
            score -= 7
            warnings.append("No 'Education' section detected.")
        if "experience" not in cleaned and "work" not in cleaned and "internship" not in cleaned:
            score -= 7
            warnings.append("No 'Experience' or 'Internship' section detected.")
        if "skills" not in cleaned and "technical" not in cleaned:
            score -= 5
            warnings.append("No 'Skills' section detected — add a clear technical skills section.")
        if "projects" not in cleaned and "portfolio" not in cleaned:
            score -= 3
            warnings.append("No 'Projects' section detected — important for freshers.")

        # ── Quantified achievements ──
        numbers = re.findall(r"\d+", resume_text)
        has_metrics = any(
            sym in resume_text for sym in ["%", "$", "x ", "X ", "#"]
        ) or len(numbers) > 5
        if not has_metrics:
            score -= 8
            warnings.append("No quantified achievements found — add numbers (%, $, x, #) to bullet points.")
        elif len(numbers) < 3:
            score -= 3
            warnings.append("Few quantified metrics — try to quantify more achievements.")

        # ── Bullet points ──
        bullet_count = parsed_data.get("bullet_count", 0)
        if bullet_count == 0:
            score -= 5
            warnings.append("No bullet points detected — use bullet points for achievements and responsibilities.")
        elif bullet_count < 5:
            score -= 2
            warnings.append("Few bullet points — consider adding more to describe your achievements.")

        # ── Table detection ──
        if parsed_data.get("has_tables", False):
            score -= 8
            warnings.append("Table-like formatting detected — ATS parsers often misread tables. Use single-column layout.")

        # ── Positive indicators ──
        contact = parsed_data.get("contact_info", {})
        if contact.get("emails"):
            info.append("Email address detected — contact information looks good.")
        if contact.get("has_github") or contact.get("has_linkedin"):
            links_found = []
            if contact.get("has_github"):
                links_found.append("GitHub")
            if contact.get("has_linkedin"):
                links_found.append("LinkedIn")
            info.append(f"{' and '.join(links_found)} profile link(s) detected — good for recruiter review.")

        if bullet_count >= 8:
            info.append("Good use of bullet points for describing experience and projects.")
        if 400 <= word_count <= 800:
            info.append("Resume length is in the ideal range (400-800 words).")

        return {
            "score": max(score, 0),
            "warnings": warnings,
            "info": info,
        }

    def calculate_composite_score(self, resume_text, detected, all_skills, ats_score, jd_score, parsed_data):
        """
        Calculate weighted composite score from all agent results.
        Improved weighting with more factors.
        """
        weights = {
            "skills": 0.30,
            "ats": 0.20,
            "sections": 0.18,
            "length": 0.07,
            "jd": 0.15,
            "bullets": 0.05,
            "contact": 0.05,
        }

        # Skill score
        skill_score = (len(detected) / len(all_skills) * 100) if all_skills else 0

        # Section coverage
        sections_found = len(parsed_data.get("sections_found", []))
        section_score = (sections_found / len(SECTION_CHECKLIST)) * 100

        # Length score
        word_count = parsed_data.get("word_count", len(resume_text.split()))
        if word_count < 200:
            length_score = 25
        elif word_count < 350:
            length_score = 55
        elif word_count < 700:
            length_score = 100
        elif word_count < 1200:
            length_score = 85
        else:
            length_score = 65

        # Bullet score
        bullet_count = parsed_data.get("bullet_count", 0)
        bullet_score = min(bullet_count / 10 * 100, 100)

        # Contact completeness
        contact = parsed_data.get("contact_info", {})
        contact_score = 0
        if contact.get("emails"):
            contact_score += 40
        if contact.get("phones"):
            contact_score += 20
        if contact.get("has_linkedin"):
            contact_score += 20
        if contact.get("has_github"):
            contact_score += 20

        # JD contribution
        jd_contribution = jd_score if jd_score is not None else 50

        total = (
            skill_score * weights["skills"] +
            ats_score * weights["ats"] +
            section_score * weights["sections"] +
            length_score * weights["length"] +
            jd_contribution * weights["jd"] +
            bullet_score * weights["bullets"] +
            contact_score * weights["contact"]
        )
        return round(total, 1)

    def _clean(self, text):
        text = text.lower()
        text = re.sub(r"[^a-z0-9\s\.\+\#]", " ", text)
        return re.sub(r"\s+", " ", text).strip()
