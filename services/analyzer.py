"""Transparent, rule-based project request analysis for BriefReady."""
import re

VAGUE_TERMS = {
    "modern": "Describe the visual style or provide a reference.",
    "attractive": "What visual qualities should the design have?",
    "simple": "Which parts should be simple, and for which users?",
    "user-friendly": "Name the user tasks that should be easy to complete.",
    "quickly": "Give a specific delivery date or timeline.",
    "asap": "What is the actual deadline?",
    "easy": "Explain what should be easy and how success is measured.",
    "fast": "Specify a measurable speed or response-time target.",
    "best": "Which measurable criteria define the preferred solution?",
    "secure": "Which security controls or standards are required?",
    "scalable": "What expected user or data volume must be supported?"
}

FIELDS = [
    ("Target users", r"\b(users?|customers?|students?|patients?|admins?|audience)\b"),
    ("Platform", r"\b(website|web app|web application|android|ios|mobile app|desktop)\b"),
    ("Core features", r"\b(feature|function|allow|enable|support|include|provide|manage|track|search|book|pay|login|register)\b"),
    ("Budget", r"(\bbudget\b|\bcost\b|\bprice\b|₹|\$)"),
    ("Timeline", r"\b(deadline|due date|delivery date|by [a-z]+day|within \d+|weeks?|months?)\b"),
    ("Success criteria", r"\b(acceptance criteria|success criteria|definition of done|must pass|should achieve)\b"),
    ("Constraints", r"\b(constraint| 제한|must use|should use|technology stack|tech stack|integrat)\b")
]

ACTION_RE = re.compile(
    r"\b(want|need|should|must|include|provide|support|allow|require|build|create|develop|"
    r"manage|track|display|show|enable|let|has to|there should be)\b", re.I
)


def _sentences(text):
    # Keep bullet-list items as individual requirements as well as sentences.
    chunks = re.split(r"\n+|(?<=[.!?])\s+", text.strip())
    return [re.sub(r"^\s*[-*•\d.)]+\s*", "", part).strip() for part in chunks if part.strip()]


def analyze_request(project_request):
    confirmed, unclear, checklist, questions = [], [], [], []
    seen_questions = set()

    for index, sentence in enumerate(_sentences(project_request), start=1):
        vague = [term for term in VAGUE_TERMS if re.search(r"\b" + re.escape(term) + r"\b", sentence, re.I)]
        item = {"id": f"req-{index}", "requirement": sentence}
        if vague:
            unclear.append({
                **item,
                "terms": vague,
                "reason": "This wording is subjective or not measurable.",
                "suggestion": " ".join(VAGUE_TERMS[term] for term in vague)
            })
            for term in vague:
                question = f"What does '{term}' mean in this requirement? {VAGUE_TERMS[term]}"
                if question not in seen_questions:
                    questions.append({"id": f"q-{len(questions)+1}", "question": question, "related_to": sentence})
                    seen_questions.add(question)
        elif ACTION_RE.search(sentence):
            confirmed.append(item)
            checklist.append({"id": item["id"], "task": sentence})

    missing = []
    lower = project_request.lower()
    for label, pattern in FIELDS:
        if not re.search(pattern, lower, re.I):
            missing.append({"field": label, "status": "Not clearly specified"})
            question = f"What should be specified for {label.lower()}?"
            questions.append({"id": f"q-{len(questions)+1}", "question": question, "related_to": label})

    return {
        "original_request": project_request,
        "confirmed": confirmed,
        "unclear": unclear,
        "missing": missing,
        "checklist": checklist,
        "questions": questions,
        "method": "Rule-based analysis: suggestions are heuristic and should be reviewed by a human."
    }
