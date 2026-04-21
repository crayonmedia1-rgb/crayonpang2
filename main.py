from fastapi import FastAPI, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import json, time, os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

LEADERBOARD_FILE = "/tmp/leaderboard.json"

def load_lb():
    if os.path.exists(LEADERBOARD_FILE):
        try:
            with open(LEADERBOARD_FILE) as f:
                return json.load(f)
        except:
            pass
    return []

def save_lb(data):
    with open(LEADERBOARD_FILE, "w") as f:
        json.dump(data, f)

@app.get("/")
def root():
    return {"status": "ok"}

@app.get("/leaderboard")
def get_leaderboard():
    lb = load_lb()
    lb.sort(key=lambda x: x["score"], reverse=True)
    return lb[:20]

@app.post("/leaderboard")
def post_score(name: str = Form(...), score: int = Form(...), stage: int = Form(1)):
    lb = load_lb()
    lb = [x for x in lb if x["name"] != name]
    lb.append({"name": name, "score": score, "stage": stage, "time": int(time.time())})
    lb.sort(key=lambda x: x["score"], reverse=True)
    lb = lb[:50]
    save_lb(lb)
    rank = next((i+1 for i,x in enumerate(lb) if x["name"]==name), None)
    return {"rank": rank, "total": len(lb)}

@app.options("/leaderboard")
def options_lb():
    return JSONResponse({}, headers={
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
        "Access-Control-Allow-Headers": "*",
    })
