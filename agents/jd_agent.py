"""
Agent 3 — Job Description Matching Agent
Compares the resume with an optional job description.
Extracts keywords, calculates match score using bigram/trigram matching,
and returns matched and missing keywords.
"""

import re
from collections import Counter


STOP_WORDS = {
    "and", "the", "to", "of", "in", "a", "for", "with", "is", "are",
    "you", "we", "our", "will", "be", "as", "or", "an", "at", "on",
    "that", "this", "by", "from", "your", "have", "it", "they", "their",
    "can", "not", "but", "all", "more", "about", "if", "which", "who",
    "what", "when", "how", "been", "has", "had", "was", "were", "than",
    "also", "into", "such", "should", "would", "could", "may", "must",
    "shall", "its", "each", "other", "some", "do", "does", "did",
    "being", "these", "those", "own", "very", "just", "because",
    "through", "between", "both", "before", "after", "during",
    "above", "below", "under", "over", "again", "then", "once",
    "here", "there", "where", "why", "any", "most", "only", "same",
    "able", "per", "work", "working", "using", "used", "new",
    "role", "team", "company", "join", "looking", "seeking",
    "experience", "years", "year", "strong", "preferred", "required",
    "including", "well", "etc", "within", "across", "ensure",
}

# Common tech bigrams and trigrams to look for
TECH_PHRASES = [
    "machine learning", "deep learning", "computer vision",
    "natural language processing", "data science", "data engineering",
    "web development", "mobile development", "cloud computing",
    "ci cd", "ci/cd", "rest api", "restful api", "graphql api",
    "react native", "node js", "node.js", "next js", "next.js",
    "vue js", "vue.js", "angular js", "express js",
    "spring boot", "ruby on rails",
    "amazon web services", "google cloud", "microsoft azure",
    "docker compose", "version control", "agile development",
    "test driven", "object oriented", "design patterns",
    "project management", "problem solving", "full stack",
    "front end", "back end", "user experience", "user interface",
    "big data", "data structures", "system design",
    "aws lambda", "api gateway", "sql server",
    "power bi", "scikit learn",
]


class JDAgent:
    """Matches resume against a job description for keyword alignment."""

    def run(self, resume_text, jd_text, parsed_data=None):
        """
        Compare resume to JD and return match analysis.
        Returns dict with score, matched keywords, and missing keywords.
        """
        if not jd_text or len(jd_text.strip()) < 20:
            return {"score": None, "matched": [], "missing": []}

        cleaned_jd = self._clean(jd_text)
        cleaned_resume = self._clean(resume_text)

        # Extract multi-word phrases first
        phrase_matched, phrase_missing = self._match_phrases(cleaned_resume, cleaned_jd)

        # Extract significant single keywords
        jd_keywords = self._extract_keywords(cleaned_jd)
        resume_words = set(cleaned_resume.split())

        word_matched = sorted(list(jd_keywords & resume_words))
        word_missing_raw = list(jd_keywords - resume_words)

        # Rank missing keywords by frequency in JD (most important first)
        word_freq = Counter(cleaned_jd.split())
        word_missing = sorted(word_missing_raw, key=lambda w: -word_freq.get(w, 0))

        # Combine and deduplicate
        all_matched = list(dict.fromkeys(phrase_matched + word_matched))[:25]
        all_missing = list(dict.fromkeys(phrase_missing + word_missing))[:15]

        # Remove matched items from missing
        matched_set = set(all_matched)
        all_missing = [m for m in all_missing if m not in matched_set]

        # Calculate score based on both words and phrases
        total_keywords = len(jd_keywords) + len([p for p in TECH_PHRASES if p in cleaned_jd])
        total_matched = len(all_matched)
        score = round((total_matched / max(total_keywords, 1)) * 100, 1) if total_keywords else 0
        score = min(score, 100)

        return {
            "score": score,
            "matched": all_matched,
            "missing": all_missing[:15],
        }

    def _extract_keywords(self, cleaned_text):
        """Extract significant keywords (no stop words, length > 2)."""
        words = cleaned_text.split()
        return set(
            w for w in words
            if len(w) > 2 and w not in STOP_WORDS and not w.isdigit()
        )

    def _match_phrases(self, cleaned_resume, cleaned_jd):
        """Match multi-word tech phrases between resume and JD."""
        matched = []
        missing = []
        for phrase in TECH_PHRASES:
            if phrase in cleaned_jd:
                if phrase in cleaned_resume:
                    matched.append(phrase)
                else:
                    missing.append(phrase)
        return matched, missing

    def _clean(self, text):
        text = text.lower()
        text = re.sub(r"[^a-z0-9\s\.\+\#\/]", " ", text)
        return re.sub(r"\s+", " ", text).strip()
