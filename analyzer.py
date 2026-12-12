"""Core resume-vs-job-description analysis.

Pure Python (no web framework, no external APIs) so it can be unit-tested
in isolation and reused from a CLI, a Flask app, or anything else.

The approach is deliberately transparent rather than "AI magic":
1. A curated catalogue of skills (with aliases) is matched against both
   texts using word-boundary regexes.
2. Significant keywords are extracted from the job description by
   frequency, after removing stop words.
3. The score weights skill coverage most heavily, then keyword coverage.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field

# Canonical skill -> aliases that should also count as that skill.
# Aliases are matched case-insensitively on word boundaries.
SKILL_CATALOGUE: dict[str, list[str]] = {
    "Python": ["python"],
    "JavaScript": ["javascript", "js"],
    "TypeScript": ["typescript"],
    "Java": ["java"],
    "C++": ["c++"],
    "C#": ["c#"],
    "Go": ["golang", "go"],
    "Rust": ["rust"],
    "SQL": ["sql", "mysql", "postgresql", "postgres", "sqlite"],
    "HTML": ["html", "html5"],
    "CSS": ["css", "css3"],
    "React": ["react", "reactjs", "react.js"],
    "Angular": ["angular"],
    "Vue.js": ["vue", "vue.js", "vuejs"],
    "Node.js": ["node.js", "nodejs", "node"],
    "Flask": ["flask"],
    "Django": ["django"],
    "FastAPI": ["fastapi"],
    "REST APIs": ["rest api", "rest apis", "restful"],
    "Git": ["git", "github", "gitlab"],
    "Docker": ["docker", "containers", "containerization"],
    "Kubernetes": ["kubernetes", "k8s"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure"],
    "Google Cloud": ["google cloud", "gcp"],
    "Linux": ["linux", "unix"],
    "Machine Learning": ["machine learning", "ml models", "scikit-learn", "sklearn"],
    "Deep Learning": ["deep learning", "neural networks", "tensorflow", "pytorch", "keras"],
    "Data Analysis": ["data analysis", "pandas", "numpy", "data analytics"],
    "Data Visualization": ["data visualization", "matplotlib", "tableau", "power bi"],
    "Excel": ["excel", "spreadsheets"],
    "Agile": ["agile", "scrum", "kanban"],
    "CI/CD": ["ci/cd", "continuous integration", "continuous delivery", "jenkins", "github actions"],
    "Testing": ["unit testing", "pytest", "jest", "test-driven", "tdd"],
    "MongoDB": ["mongodb", "mongo"],
    "Redis": ["redis"],
    "Communication": ["communication", "stakeholder management"],
    "Team Leadership": ["team leadership", "mentoring", "led a team", "team lead"],
    "Project Management": ["project management", "roadmapping", "jira"],
}

STOP_WORDS = frozenset(
    """
    a an the and or but if then else for to of in on at by with from as is are
    was were be been being have has had do does did will would shall should
    can could may might must you your yours we our ours they their theirs he
    she it its this that these those who whom what which when where why how
    all any both each few more most other some such no nor not only own same
    so than too very just about into over after before between through during
    out up down off again further once here there job role work working team
    experience years year required requirements responsibilities candidate
    ideal strong excellent good great ability able including include includes
    etc using use used day days looking join help build building develop
    developing ensure support across within well new first
    """.split()
)


def _alias_pattern(alias: str) -> re.Pattern[str]:
    # \b does not work well next to symbols like + or #, so anchor with
    # lookarounds that reject adjacent word characters instead.
    return re.compile(r"(?<!\w)" + re.escape(alias) + r"(?!\w)", re.IGNORECASE)


_COMPILED: dict[str, list[re.Pattern[str]]] = {
    skill: [_alias_pattern(a) for a in aliases]
    for skill, aliases in SKILL_CATALOGUE.items()
}


def find_skills(text: str) -> list[str]:
    """Return the canonical skills mentioned in *text*, sorted."""
    if not text:
        return []
    return sorted(
        skill
        for skill, patterns in _COMPILED.items()
        if any(p.search(text) for p in patterns)
    )


def extract_keywords(text: str, limit: int = 25) -> list[str]:
    """Most frequent significant words in *text* (stop words removed)."""
    words = re.findall(r"[a-z][a-z0-9+#.-]{2,}", (text or "").lower())
    counts = Counter(w.strip(".-") for w in words if w.strip(".-") not in STOP_WORDS)
    return [word for word, _ in counts.most_common(limit) if word]


@dataclass
class AnalysisResult:
    score: int  # 0-100
    matched_skills: list[str] = field(default_factory=list)
    missing_skills: list[str] = field(default_factory=list)
    extra_skills: list[str] = field(default_factory=list)
    matched_keywords: list[str] = field(default_factory=list)
    missing_keywords: list[str] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "score": self.score,
            "matched_skills": self.matched_skills,
            "missing_skills": self.missing_skills,
            "extra_skills": self.extra_skills,
            "matched_keywords": self.matched_keywords,
            "missing_keywords": self.missing_keywords,
            "suggestions": self.suggestions,
        }


def _suggestions(missing_skills: list[str], score: int) -> list[str]:
    tips: list[str] = []
    if missing_skills:
        shown = ", ".join(missing_skills[:5])
        tips.append(
            f"The job asks for {shown} but your resume does not mention "
            "them. Add them only if you genuinely have that experience, "
            "ideally with a project or result that proves it."
        )
    if score < 50:
        tips.append(
            "Overall match is low. Mirror the job description's wording for "
            "skills you do have, and quantify achievements (numbers, scale, impact)."
        )
    elif score < 80:
        tips.append(
            "Decent match. Move your most relevant experience to the top and "
            "make sure every matched skill appears in a concrete bullet point."
        )
    else:
        tips.append(
            "Strong match. Keep the resume focused and tailor the summary "
            "line to this specific role."
        )
    return tips


def analyze(resume_text: str, job_description: str) -> AnalysisResult:
    """Compare a resume against a job description and score the match."""
    if not (resume_text or "").strip():
        raise ValueError("Resume text is empty.")
    if not (job_description or "").strip():
        raise ValueError("Job description is empty.")

    resume_skills = set(find_skills(resume_text))
    job_skills = set(find_skills(job_description))
    matched_skills = sorted(resume_skills & job_skills)
    missing_skills = sorted(job_skills - resume_skills)
    extra_skills = sorted(resume_skills - job_skills)

    keywords = extract_keywords(job_description)
    resume_lower = resume_text.lower()
    matched_keywords = [k for k in keywords if k in resume_lower]
    missing_keywords = [k for k in keywords if k not in resume_lower]

    # Weighting: skills are the strongest signal (70%), general keyword
    # coverage fills in the rest (30%). If the job description names no
    # catalogue skills, fall back to keywords alone.
    keyword_ratio = len(matched_keywords) / len(keywords) if keywords else 0.0
    if job_skills:
        skill_ratio = len(matched_skills) / len(job_skills)
        score = round(100 * (0.7 * skill_ratio + 0.3 * keyword_ratio))
    else:
        score = round(100 * keyword_ratio)

    return AnalysisResult(
        score=max(0, min(100, score)),
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        extra_skills=extra_skills,
        matched_keywords=matched_keywords,
        missing_keywords=missing_keywords,
        suggestions=_suggestions(missing_skills, score),
    )
