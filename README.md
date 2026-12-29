# BriefReady

BriefReady turns a rough project request into a reviewable project brief.

## Core workflow
1. Paste a project request.
2. Review detected clear requirements, vague statements, and missing information.
3. Answer clarification questions.
4. Approve or remove proposed deliverables.
5. Generate, copy, or download a Markdown project brief.

## Run locally
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
pip install -r requirements.txt
python app.py
``
Open http://127.0.0.1:5000.

## Deployment
Use a Python 3.11+ environment. Install dependencies with `pip install -r requirements.txt` and start with `gunicorn app:app` (add Gunicorn to requirements if your host requires it). The app reads the hosting platform's `PORT` environment variable when run directly.

## Important limitation
The current analyzer is deterministic and rule-based. It does not call an LLM and cannot reliably understand every sentence. Its findings are suggestions, not verified facts. The user must review the scope and confirm estimates, constraints, and acceptance criteria with the client.
