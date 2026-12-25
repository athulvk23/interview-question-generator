import io
import json
import sqlite3
from pathlib import Path

import pytest

from interview_questions import generate_questions, identify_role, match_score, parse_resume, read_resume
from interview_questions.__main__ import main
from interview_questions.engine import CATEGORIES, ROLES, find_skills, find_years

SAMPLE = Path(__file__).parent.parent / "examples" / "sample_resume.txt"


@pytest.fixture
def resume():
    return parse_resume(read_resume(SAMPLE))


def test_parses_the_basics(resume):
    assert resume.name == "Priya Sharma"
    assert resume.email == "priya.sharma@example.com"
    assert resume.phone == "+91 98765 43210"
    assert resume.years == 4
    assert resume.skills[:3] == ["react", "node.js", "typescript"]
    assert identify_role(resume) == "Full Stack Developer"


def test_questions_are_about_this_resume(resume):
    questions = generate_questions(resume)
    assert tuple(questions) == CATEGORIES
    assert all(len(items) == len(set(items)) == 5 for items in questions.values())
    assert "React" in questions["skill"][0]
    assert '"Library Management System"' in questions["project"][0]
    assert '"Campus Events App"' in questions["project"][1]
    assert "Hackathon" in questions["achievement"][0]
    assert questions == generate_questions(resume)


def test_missing_job_skills_are_asked_about(resume):
    skill = generate_questions(resume, focus_skills=["Kubernetes", "React"])["skill"]
    assert len([q for q in skill if "does not mention" in q]) == 1
    assert any("Kubernetes" in q for q in skill)


@pytest.mark.parametrize("role", ROLES)
def test_every_role_has_questions_and_can_be_detected(role):
    assert len(ROLES[role]["questions"]) >= 5
    text = f"{role}\nSkills\n" + ", ".join(ROLES[role]["skills"])
    assert identify_role(parse_resume(text)) == role


def test_skills_match_whole_words_only():
    assert find_skills("I like Java") == ["java"]
    assert "java" not in find_skills("JavaScript")
    assert find_skills("We go for a walk and react to news") == []
    assert find_skills("", "Go, R, C++") == ["go", "r", "c++"]


def test_years_ignores_other_numbers():
    assert find_years("Aged 24 years. Born 2001.") == 0
    assert find_years("Experience: 3.5 years") == 3.5


def test_match_score():
    assert match_score(["react", "git"], ["React", "Docker"]) == 50
    assert match_score([], []) == 0


def test_reads_docx():
    from docx import Document
    document = Document()
    document.add_paragraph("Asha Rao")
    document.add_table(1, 1).cell(0, 0).text = "Python"
    buffer = io.BytesIO()
    document.save(buffer)
    buffer.seek(0)
    assert "Python" in read_resume(buffer, "cv.docx")


@pytest.mark.parametrize("name,data", [("a.exe", b"x"), ("a.pdf", b"junk"), ("a.docx", b"junk"), ("a.txt", b"  ")])
def test_unusable_files_raise_a_clear_error(name, data):
    with pytest.raises(ValueError):
        read_resume(io.BytesIO(data), name)


def test_command_line(tmp_path, capsys):
    db = tmp_path / "q.db"
    assert main([str(SAMPLE), "--json", "--count", "2", "--db", str(db)]) == 0
    assert json.loads(capsys.readouterr().out)[0]["name"] == "Priya Sharma"
    conn = sqlite3.connect(db)
    assert conn.execute("SELECT count(*) FROM questions").fetchone()[0] == 8
    conn.close()
    assert main([str(tmp_path / "missing.pdf")]) == 1
