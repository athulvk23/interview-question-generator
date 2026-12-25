"""Command line: python -m interview_questions resume.pdf"""
import argparse
import json
import sys
from pathlib import Path

from .engine import ROLES, display, generate_questions, identify_role, parse_resume, read_resume
from .storage import save

TITLES = {"role": "Role", "skill": "Skills", "project": "Projects", "achievement": "Achievements"}


def main(argv=None):
    parser = argparse.ArgumentParser(prog="interview_questions", description="Generate interview questions from resumes.")
    parser.add_argument("resumes", nargs="+", type=Path, help="PDF, DOCX or TXT files")
    parser.add_argument("--role", choices=sorted(ROLES), metavar="ROLE", help="role to interview for (default: detected)")
    parser.add_argument("--skills", default="", help="comma-separated skills the job needs")
    parser.add_argument("--count", type=int, default=5, help="questions per category (default: 5)")
    parser.add_argument("--json", action="store_true", help="print JSON")
    parser.add_argument("--db", type=Path, help="also save to this SQLite file")
    args = parser.parse_args(argv)
    if args.count < 1:
        parser.error("--count must be at least 1")

    results, failed = [], False
    for path in args.resumes:
        try:
            resume = parse_resume(read_resume(path), path.stem)
        except (ValueError, OSError) as error:
            print(f"{path}: {error}", file=sys.stderr)
            failed = True
            continue
        role = args.role or identify_role(resume)
        focus = [s.strip() for s in args.skills.split(",") if s.strip()]
        questions = generate_questions(resume, role, focus, args.count)
        if args.db:
            save(args.db, resume.name, path, role, questions)
        results.append({"file": str(path), "name": resume.name, "role": role,
                        "skills": [display(s) for s in resume.skills], "questions": questions})

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        for result in results:
            print(f"\n{result['name']} - {result['role']}\nSkills: {', '.join(result['skills']) or 'none found'}")
            for kind, items in result["questions"].items():
                print(f"\n{TITLES[kind]}")
                for number, question in enumerate(items, 1):
                    print(f"  {number}. {question}")
    return 1 if failed else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
