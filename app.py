import re
from functools import lru_cache
from pathlib import Path

import numpy as np


from flask import Flask, jsonify, send_file


import cluster
import comparisons




import main

HERE = Path(__file__).parent


STUDY = HERE / "data" / "FPP"




POINTS = 300

app = Flask(__name__)


def drive_files(pid, drive):
    return sorted(STUDY.joinpath(pid).glob(f"FPP_Sub_{pid}_Drive_{drive}*.plt"))


def squeeze(series):
    step = max(1, len(series) // POINTS)
    return series.groupby(np.arange(len(series)) // step).max().round(3).tolist()


@lru_cache(maxsize=32)
def load_drive(pid, drive):








    names, frames = [], []
    for f in drive_files(pid, drive):
        main.load_data(names, frames, f)
    if not frames:
        return None
    df = frames[0]
    both = comparisons.Both_Pedal_Pressure_Score(df)






    return {
        "brake": squeeze(df["Brake_Pedal_Force"]),
        "gas": squeeze(df["Accelerator_Pedal_Position"]),
        "reaction": squeeze(df["Reaction_Time"]),
        "lane": squeeze(df["Lane_Offset"].abs().fillna(0)),
        "speedDiff": squeeze((df["Velocity"] - df["Speed_Limit"] * 0.44704).abs().fillna(0)),
        "headway": squeeze(df["Headway_Time"].clip(upper=5).fillna(0)),
        "wheelMove": squeeze(df["Steering_Wheel_Position"].diff().abs().fillna(0)),
        "wheelStopped": squeeze(df["Steering_Wheel_Position"].diff().abs().where(df["Acceleration"].abs() < 0.1, 0).fillna(0)),
        "wheel": squeeze(df["Steering_Wheel_Position"].abs().fillna(0)),
        "blinker": squeeze(((df["Left_Blinker"] > 0) | (df["Right_Blinker"] > 0)).astype(float)),
        "both": squeeze(((df["Brake_Pedal_Force"] > 0.5) & (df["Accelerator_Pedal_Position"] > 2.0)).astype(float)),
        "bothPct": round(both / len(df) * 100, 1),
        "minutes": round(len(df) / 3600, 1),
    }


@lru_cache(maxsize=1)
def cluster_scores():




    names, frames = [], []
    for f in sorted(STUDY.rglob("*.plt")):





        main.load_data(names, frames, f)
    df = cluster.participant_table(names, frames)
    scores = {t: cluster.score(df, cols) for t, cols in cluster.TESTS.items()}
    return {pid: {t: int(s[pid]) for t, s in scores.items()} for pid in df.index}


@app.get("/api/clusters")
def clusters():
    return jsonify(cluster_scores())


@app.get("/")
def index():




    return send_file(HERE / "frontend.html")


@app.get("/api/participants")
def participants():
    out = {}
    for d in sorted(p for p in STUDY.iterdir() if p.is_dir()):





        drives = {int(m.group(1)) for f in d.glob("*.plt") if (m := re.search(r"Drive_(\d)", f.name))}
        out[d.name] = sorted(drives)
    return jsonify(out)


@app.get("/api/drive/<pid>/<int:drive>")
def drive(pid, drive):


    
    data = load_drive(pid, drive) if pid.isdigit() else None
    return jsonify(data) if data else ("not found", 404)


if __name__ == "__main__":
    app.run(port=5001)
