# Interview Question Generator

Reads a resume (PDF, DOCX or TXT), detects the role and skills, and writes interview questions about that person's skills, projects and achievements. It runs offline, needs no AI model, and gives the same questions for the same resume.

## Use

```bash
pip install -r requirements.txt
python -m interview_questions examples/sample_resume.txt
```

| Option | Effect |
| --- | --- |
| `--role "Data Scientist"` | Interview for this role instead of the detected one |
| `--skills "Python, Docker"` | Skills the job needs; gaps in the resume are asked about |
| `--count 3` | Questions per category |
| `--json` | Print JSON |
| `--db questions.db` | Also save to SQLite |

Roles, their skills and their questions are in `interview_questions/roles.json`. Edit it to add your own.

## Limits

Detection uses keywords and section headings, so unusual layouts may be misread, and scanned PDFs without text are rejected. Treat the questions as a starting point, not as a judgement of the candidate.

## Test

```bash
pip install -r requirements-dev.txt
python -m pytest
```
