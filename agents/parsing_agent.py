"""
Agent 1 — Resume Parsing Agent
Extracts structured information from uploaded resumes (PDF/DOCX).
Detects sections, normalizes text, and prepares data for analysis.
"""

import re
import pdfplumber
import docx


SECTION_CHECKLIST = [
    "education", "experience", "projects", "skills",
    "certifications", "achievements", "summary", "contact"
]

# Patterns for section header detection (more accurate than substring matching)
SECTION_PATTERNS = {
    "education": r"\b(education|academic|qualification|degree)\b",
    "experience": r"\b(experience|employment|work\s*history|internship|professional)\b",
    "projects": r"\b(projects?|portfolio|personal\s*projects?)\b",
    "skills": r"\b(skills?|technical\s*skills?|core\s*competenc|proficienc)\b",
    "certifications": r"\b(certifications?|certificates?|courses?|training)\b",
    "achievements": r"\b(achievements?|accomplishments?|awards?|honors?|activities?)\b",
    "summary": r"\b(summary|objective|profile|about\s*me|professional\s*summary)\b",
    "contact": r"\b(contact|email|phone|address|linkedin|github)\b",
}

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"[\+]?[\d\s\-\(\)]{7,15}")
LINK_RE = re.compile(r"https?://[^\s,)\"']+|(?:linkedin\.com|github\.com)/[^\s,)\"']+", re.I)


class ParsingAgent:
    """Extracts and structures resume content from PDF/DOCX files."""

    def run(self, file):
        """
        Parse a resume file and return structured data.
        Returns dict with raw_text, sections, contact info, word_count, etc.
        """
        raw_text = self._extract_text(file)
        cleaned = self._clean_text(raw_text)

        sections_found, sections_missing = self._detect_sections(cleaned)
        contact_info = self._extract_contact(raw_text)
        bullet_count = self._count_bullets(raw_text)
        word_count = len(raw_text.split())

        # Detect potential issues
        has_tables = self._detect_tables(raw_text)
        line_count = raw_text.count("\n")

        return {
            "raw_text": raw_text,
            "cleaned_text": cleaned,
            "sections_found": sections_found,
            "sections_missing": sections_missing,
            "contact_info": contact_info,
            "bullet_count": bullet_count,
            "word_count": word_count,
            "line_count": line_count,
            "has_tables": has_tables,
        }

    def analyze_skills(self, resume_text, role_data):
        """Analyze skills against a role's expected skill set."""
        all_skills = role_data.get("core", []) + role_data.get("tools", []) + role_data.get("bonus", [])
        cleaned = self._clean_text(resume_text)

        detected, missing = [], []
        for skill in all_skills:
            # Use word boundary matching for better accuracy
            pattern = r"\b" + re.escape(skill) + r"\b"
            if re.search(pattern, cleaned):
                detected.append(skill)
            else:
                missing.append(skill)

        core_detected = [s for s in role_data.get("core", []) if s in detected]
        core_missing = [s for s in role_data.get("core", []) if s in missing]

        return detected, missing, core_detected, core_missing

    # ── Private helpers ──────────────────────────────────────────

    def _extract_text(self, file):
        """Extract raw text from PDF or DOCX."""
        text = ""
        if file.filename.endswith(".pdf"):
            with pdfplumber.open(file) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        elif file.filename.endswith(".docx"):
            doc = docx.Document(file)
            for para in doc.paragraphs:
                text += para.text + "\n"
        return text

    def _clean_text(self, text):
        """Lowercase and normalize text for matching."""
        text = text.lower()
        text = re.sub(r"[^a-z0-9\s\.\+\#]", " ", text)
        return re.sub(r"\s+", " ", text).strip()

    def _detect_sections(self, cleaned_text):
        """Use regex patterns for more accurate section detection."""
        found, missing = [], []
        for section, pattern in SECTION_PATTERNS.items():
            if re.search(pattern, cleaned_text):
                found.append(section)
            else:
                missing.append(section)
        return found, missing

    def _extract_contact(self, raw_text):
        """Extract email, phone, and links from resume."""
        emails = EMAIL_RE.findall(raw_text)
        phones = PHONE_RE.findall(raw_text)
        links = LINK_RE.findall(raw_text)

        # Filter noisy phone matches
        phones = [p.strip() for p in phones if len(re.sub(r"\D", "", p)) >= 7]

        return {
            "emails": emails[:3],
            "phones": phones[:2],
            "links": links[:5],
            "has_linkedin": any("linkedin" in l.lower() for l in links),
            "has_github": any("github" in l.lower() for l in links),
        }

    def _count_bullets(self, raw_text):
        """Count bullet points and list items."""
        bullet_chars = ["•", "●", "◦", "▪", "■", "-", "–", "→"]
        count = 0
        for line in raw_text.split("\n"):
            stripped = line.strip()
            if any(stripped.startswith(b) for b in bullet_chars):
                count += 1
            elif re.match(r"^\d+[\.\)]\s", stripped):
                count += 1
        return count

    def _detect_tables(self, raw_text):
        """Heuristic: detect table-like structures."""
        lines = raw_text.split("\n")
        tab_lines = sum(1 for l in lines if "\t" in l or l.count("  ") > 3)
        return tab_lines > 5
