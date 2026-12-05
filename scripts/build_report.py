"""Build the eval report site in data/eval/report/site/: index.html (from scripts/report_index.html),
data.json, thumbs and MP3 answers.

    python scripts/build_report.py            # after eval_judge.py score (verdicts optional)

Reads eval/qa.jsonl, data/eval/runs/<model>/{summary.json,results.jsonl,answers/*.wav},
data/eval/judge/{graded.jsonl,scores.json} (if present) and data/eval/report/notes.json
(per-model write-up + conclusion, written by hand after grading).
"""
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVAL = ROOT / "data" / "eval"
SITE = EVAL / "report" / "site"

MODELS = {
    "qwen3vl-2b": {"name": "Qwen3-VL-2B", "params": 2, "build": "Prebuilt RKLLM (HanzoHuang), toolkit 1.3.1, w8a8",
                   "license": "Apache-2.0"},
    "qwen3vl-4b": {"name": "Qwen3-VL-4B", "params": 4, "build": "Prebuilt RKLLM (HanzoHuang), toolkit 1.3.1, w8a8",
                   "license": "Apache-2.0"},
    "internvl35-2b": {"name": "InternVL3.5-2B", "params": 2, "build": "Prebuilt RKLLM, w8a8",
                      "license": "Apache-2.0"},
    "internvl35-4b": {"name": "InternVL3.5-4B", "params": 4, "build": "Prebuilt RKLLM, w8a8",
                      "license": "Apache-2.0"},
    "qwen35-2b": {"name": "Qwen3.5-2B", "params": 2, "build": "Our conversion, rkllm-toolkit 1.3.1, w8a8",
                  "license": "Apache-2.0"},
    "qwen35-4b": {"name": "Qwen3.5-4B", "params": 4, "build": "Our conversion, rkllm-toolkit 1.3.1, w8a8",
                  "license": "Apache-2.0"},
    "vintern-3b": {"name": "Vintern-3B-beta", "params": 3, "build": "Our conversion, rkllm-toolkit 1.3.1, w8a8",
                   "license": "Non-commercial (Qwen Research)"},
}
KEEP = ("id", "stt", "answer", "first_sound", "t_vision", "prefill_ms", "prefill_tokens", "gen_tokens",
        "tok_s", "audio_s", "max_gap", "temp_c")


def jsonl(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def main():
    SITE.mkdir(parents=True, exist_ok=True)
    qa = jsonl(ROOT / "eval" / "qa.jsonl")
    graded = {}
    if (EVAL / "judge" / "graded.jsonl").exists():
        for g in jsonl(EVAL / "judge" / "graded.jsonl"):
            graded[(g["model"], g["id"])] = g
    scores = json.loads((EVAL / "judge" / "scores.json").read_text(encoding="utf-8")) \
        if (EVAL / "judge" / "scores.json").exists() else {}
    notes = json.loads((EVAL / "report" / "notes.json").read_text(encoding="utf-8")) \
        if (EVAL / "report" / "notes.json").exists() else {}

    models, answers = [], {}
    for key, meta in MODELS.items():
        run = EVAL / "runs" / key
        if not (run / "summary.json").exists():
            continue
        summary = json.loads((run / "summary.json").read_text(encoding="utf-8"))
        rows = []
        for r in sorted(jsonl(run / "results.jsonl"), key=lambda r: r["id"]):
            row = {k: r.get(k) for k in KEEP}
            g = graded.get((key, r["id"]))
            if g:
                row.update(verdict=g["verdict"], reason=g["reason"], flags=g["flags"])
            rows.append(row)
            wav, mp3 = run / "answers" / f"{r['id']:03d}.wav", SITE / "audio" / key / f"{r['id']:03d}.mp3"
            if wav.exists() and not mp3.exists():
                mp3.parent.mkdir(parents=True, exist_ok=True)
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-ac", "1",
                                "-b:a", "32k", str(mp3)], check=True)
        answers[key] = rows
        models.append({"key": key, **meta, "summary": summary, "scores": scores.get(key),
                       "notes": notes.get("models", {}).get(key, {})})

    shutil.copy(ROOT / "scripts" / "report_index.html", SITE / "index.html")
    thumbs = SITE / "thumbs"
    if not thumbs.exists():
        shutil.copytree(EVAL / "report" / "thumbs", thumbs)
    data = {"budget_s": 7.0, "models": models, "answers": answers, "conclusion": notes.get("conclusion", {}),
            "items": [{k: q[k] for k in ("id", "file", "source", "question", "answer", "key_facts",
                                         "answerable", "note")} for q in qa]}
    (SITE / "data.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(models)} models, {sum(map(len, answers.values()))} answers, "
          f"{sum(1 for a in answers.values() for r in a if 'verdict' in r)} graded -> {SITE}")


if __name__ == "__main__":
    main()
