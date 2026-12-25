# Interview Question Generator

Reads a resume (PDF, DOCX or TXT), detects the role and skills, and writes interview questions about that person's skills, projects and achievements. It runs offline, needs no AI model, and gives the same questions for the same resume.

## What it is for

Interviewers get questions that fit the person instead of a generic list, and candidates can practise on their own resume.

## Screenshots

**Questions for the sample resume**

![Questions for the sample resume](docs/screenshots/question-generator-1-output.png)

All names and figures in the screenshots are made up.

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

## How it works

1. Reads the text of the resume.
2. Finds the name, contact details, skills, projects and achievements by section headings and keywords.
3. Picks the closest role from `roles.json`.
4. Fills question templates with what it found.

## Limits

Detection uses keywords and section headings, so unusual layouts may be misread, and scanned PDFs without text are rejected. Treat the questions as a starting point, not as a judgement of the candidate.

## Test

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## AI used

**Inside the app:** none. It uses rules, so it is private, free and repeatable.

**To build it:** [Claude Code](https://claude.com/claude-code) with Claude Opus 5.6 was used to rebuild my two original scripts as this package, write the tests and prepare this documentation.
