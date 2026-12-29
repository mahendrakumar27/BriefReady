
import re

VAGUE_WORDS = [
    "modern",
    "attractive",
    "simple",
    "user-friendly",
    "quickly",
    "asap",
    "easy",
    "fast",
    "best"
]

MISSING_FIELDS = {
    "Budget": ["budget", "cost", "price", "₹", "$"],
    "Deadline": [
        "deadline",
        "delivery date",
        "complete by",
        "due date"
    ],
    "Target audience": [
        "target audience",
        "customers",
        "users"
    ],
    "Platform": [
        "platform",
        "web application",
        "website",
        "mobile app"
    ],
    "Acceptance criteria": [
        "acceptance criteria",
        "definition of done"
    ]
}


def analyze_request(project_request):

    sentences = re.split(
        r'(?<=[.!?])\s+',
        project_request.strip()
    )

    confirmed = []
    unclear = []
    missing = []
    questions = []
    checklist = []

    for sentence in sentences:

        sentence = sentence.strip()

        if not sentence:
            continue

        found_vague_words = [
            word for word in VAGUE_WORDS
            if re.search(
                r'\b' + re.escape(word) + r'\b',
                sentence,
                re.IGNORECASE
            )
        ]

        if found_vague_words:

            unclear.append({
                "requirement": sentence,
                "evidence": sentence,
                "reason": "Contains vague wording: " +
                          ", ".join(found_vague_words)
            })

            questions.append(
                "What exactly do you mean by '" +
                ", ".join(found_vague_words) + "'?"
            )

        elif re.search(
            r'\b(want|need|should|must|include|provide|support|'
            r'allow|require|build|create|develop|has to)\b',
            sentence,
            re.IGNORECASE
        ):

            confirmed.append({
                "requirement": sentence,
                "evidence": sentence
            })

            checklist.append({
                "task": sentence,
                "completed": False
            })

    for field, keywords in MISSING_FIELDS.items():

        found = any(
            keyword in project_request.lower()
            for keyword in keywords
        )

        if not found:

            missing.append({
                "field": field,
                "status": "To be confirmed"
            })

            questions.append(
                "What are the requirements for " +
                field.lower() + "?"
            )

    return {
        "original_request": project_request,
        "confirmed": confirmed,
        "unclear": unclear,
        "missing": missing,
        "checklist": checklist,
        "questions": questions
    }
