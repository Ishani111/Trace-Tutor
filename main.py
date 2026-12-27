from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
import db, llm, runner
from content import EXERCISES

EX = {e[0]: dict(zip(("id", "concept", "level", "prompt", "tests"), e)) for e in EXERCISES}

@asynccontextmanager
async def lifespan(app):
    db.init()
    yield

app = FastAPI(lifespan=lifespan)

class Ask(BaseModel):
    student: str = Field(min_length=1, max_length=50)
    concept: str
    question: str = Field(max_length=2000)

class Code(BaseModel):
    student: str = Field(min_length=1, max_length=50)
    exercise: str
    code: str = Field(max_length=10000)

def state(student, concept):
    db.q("INSERT INTO mastery(student,concept) VALUES(%s,%s) ON CONFLICT DO NOTHING", student, concept)
    return db.q("SELECT *, due<=current_date AS is_due FROM mastery WHERE student=%s AND concept=%s",
                student, concept)[0]

def mistakes(student):
    return db.q("SELECT mistake, count(*) AS n FROM attempts WHERE student=%s AND mistake IS NOT NULL "
                "GROUP BY mistake ORDER BY n DESC LIMIT 3", student)

def exercise(id):
    if id not in EX:
        raise HTTPException(404, "Unknown exercise")
    return EX[id]

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.post("/api/explain")
def explain(a: Ask):
    c = db.q("SELECT * FROM concepts WHERE id=%s", a.concept)
    if not c:
        raise HTTPException(404, "Unknown concept")
    s = state(a.student, a.concept)["score"]
    level = "beginner" if s < .35 else "intermediate" if s < .7 else "advanced"
    return {"text": llm.explain(a.question, c[0]["notes"], level, mistakes(a.student))}

@app.get("/api/next")
def next_exercise(student: str, concept: str):
    score = state(student, concept)["score"]
    solved = {r["exercise"] for r in db.q(
        "SELECT exercise FROM attempts WHERE student=%s AND passed", student)}
    pool = [e for e in EX.values() if e["concept"] == concept]
    target = 1 if score < .25 else 2 if score < .5 else 3
    best = min(pool, key=lambda e: (e["id"] in solved, abs(e["level"] - target)))
    return {k: best[k] for k in ("id", "level", "prompt")}

@app.post("/api/hint")
def hint(c: Code):
    e = exercise(c.exercise)
    level = db.q("INSERT INTO hints VALUES(%s,%s,1) ON CONFLICT(student,exercise) "
                 "DO UPDATE SET level=LEAST(hints.level+1,3) RETURNING level",
                 c.student, c.exercise)[0]["level"]
    return {"level": level, "text": llm.hint(e["prompt"], c.code, level)}

@app.post("/api/submit")
def submit(c: Code):
    e = exercise(c.exercise)
    result = runner.run(c.code, e["tests"])
    m = state(c.student, e["concept"])
    h = db.q("SELECT level FROM hints WHERE student=%s AND exercise=%s", c.student, c.exercise)
    used = h[0]["level"] if h else 0
    tag, score, days = None, m["score"], m["interval_days"]
    if not result["passed"]:
        tag = llm.classify(e["prompt"], c.code, result)
        score, days = score * .9, 1
    elif m["is_due"]:  # credit only when due, so resubmitting cannot farm mastery
        score += .3 * (1 - .25 * used) * (1 - score)
        days = 1 if used else max(1, days * 2)
    db.q("UPDATE mastery SET score=%s, interval_days=%s, due=current_date+%s::int "
         "WHERE student=%s AND concept=%s", score, days, days if result["passed"] else 0,
         c.student, e["concept"])
    db.q("INSERT INTO attempts(student,exercise,passed,mistake) VALUES(%s,%s,%s,%s)",
         c.student, c.exercise, result["passed"], tag)
    return {**result, "mistake": tag}

@app.get("/api/dashboard")
def dashboard(student: str):
    rows = db.q("SELECT c.id, c.name, COALESCE(m.score,0) AS score, m.due, "
                "COALESCE(m.due<=current_date,false) AS review FROM concepts c "
                "LEFT JOIN mastery m ON m.concept=c.id AND m.student=%s ORDER BY c.name", student)
    return {"concepts": rows, "mistakes": mistakes(student)}
