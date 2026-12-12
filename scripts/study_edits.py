"""Per-item study budgets, in minutes, and editorial checks shared by FC1 manuscripts."""
import re


def calibrate(lesson, concepts, parts):
    by_id = {p["id"]: p for a in lesson["activities"] for p in a["parts"]}
    assert set(concepts) == {c["id"] for c in lesson["concepts"]}
    assert set(parts) == set(by_id), set(parts) ^ set(by_id)
    for c in lesson["concepts"]:
        c["estimatedMinutes"] = concepts[c["id"]]
        assert 4 <= c["estimatedMinutes"] <= 15
    learn = sum(c["estimatedMinutes"] for c in lesson["concepts"])
    practice = 0
    for activity in lesson["activities"]:
        for part in activity["parts"]:
            minutes = parts[part["id"]]
            worked = activity["role"] == "worked"
            assert (5 <= minutes <= 10 if worked else 2 <= minutes <= 12)
            assert worked or len(part["response"]["accepted"]) == 1 or minutes >= 4
            part["estimatedMinutes"] = minutes
        duration = sum(p["estimatedMinutes"] for p in activity["parts"])
        activity["estimatedMinutes"] = duration
        if activity["role"] == "worked":
            learn += duration
        else:
            practice += duration
    lesson.update(readingMinutes=learn, practiceMinutes=practice, estimatedMinutes=learn+practice)


def answer(part, text):
    part["solution"]["finalAnswer"] = ", ".join(part["response"]["accepted"]) + " ? " + text
