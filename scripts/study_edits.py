"""Per-item study budgets, in minutes, and editorial checks shared by FC1 manuscripts."""
from itertools import product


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
    part["solution"]["finalAnswer"] = ", ".join(part["response"]["accepted"]) + " · " + text

def verify_masks(part, correct):
    response = part["response"]
    choices = response["choices"]
    assert correct == set(response["accepted"])
    assert 0 < len(correct) < len(choices)
    for c in choices:
        assert c["marks"] == (1 if c["id"] in correct else -1)
        assert c["explanation"].strip()
    for bits in product((0, 1), repeat=len(choices)):
        selected = [c for c, bit in zip(choices, bits) if bit]
        ids = {c["id"] for c in selected}
        if len(correct) == 1 and len(ids) > 1:
            # Radio groups cannot submit more than one selection.
            assert ids != correct
            continue
        missed, wrong = correct - ids, ids - correct
        score = max(0, sum(c["marks"] for c in selected))
        assert score == max(0, len(correct) - len(missed) - len(wrong))
        assert (score == len(correct)) == (ids == correct)
    return 1 << len(choices)
