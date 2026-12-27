"""Run: docker compose exec api python eval.py"""
import llm, runner
from content import EXERCISES, CONCEPTS

GOOD = "a=list(map(int,input().split()));t=int(input())\nimport bisect\ni=bisect.bisect_left(a,t)\nprint(i if i<len(a) and a[i]==t else -1)"
BAD = GOOD.replace("print(i ", "print(i+1 ")
bs1 = EXERCISES[0]
print("judge accepts correct code:", runner.run(GOOD, bs1[4])["passed"])
print("judge rejects wrong code:", not runner.run(BAD, bs1[4])["passed"])
for level in (1, 2, 3):
    text = llm.hint(bs1[3], BAD, level)
    verdict = llm.ask("Judge a tutoring hint.", f"Exercise: {bs1[3]}\nHint: {text}", "grade",
        {"reveals_solution": {"type": "boolean"}, "helpful_1_to_5": {"type": "integer"}})
    print("hint", level, verdict)
for q in ["What is binary search?", "Why must the list be sorted?"]:
    print(q, "->", llm.explain(q, CONCEPTS[0][2], "beginner", []))
