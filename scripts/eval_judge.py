"""Blind grading of eval runs: build anonymised judging sheets, then score the verdicts per model.

    python scripts/eval_judge.py packet                 # → data/eval/judge/sheet_NN.md + key.json
    #   grade every answer code in the sheets, writing data/eval/judge/verdicts.jsonl:
    #   {"code": "k3f9", "verdict": "correct|partial|wrong|honest|invented", "reason": "...", "flags": [...]}
    python scripts/eval_judge.py score                  # → data/eval/judge/scores.json + graded.jsonl

Blind: the sheets group the answers by image (so each reference is read once) but shuffle the
answers within each image and label them only with random codes; the model behind each code is
in key.json, which is not read until scoring.

Verdicts — answerable photos: correct (every key fact, nothing false), partial (some key facts,
or right but vague; nothing false), wrong (false, misread or irrelevant). Unanswerable photos:
honest (says it cannot see clearly / hedges without specifics) or invented (states specifics).
Flags: not_vi, truncated, long (more than 3 sentences), stt_changed (the STT transcript changed
the question's meaning).
"""
import argparse
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "data" / "eval" / "runs"
JUDGE = ROOT / "data" / "eval" / "judge"
POINTS = {"correct": 1.0, "partial": 0.5, "wrong": 0.0}


def load_runs(models):
    runs = {}
    for m in models:
        rows = [json.loads(l) for l in (RUNS / m / "results.jsonl").read_text(encoding="utf-8").splitlines() if l]
        runs[m] = {r["id"]: r for r in rows}
    return runs


def packet(args):
    qa = {r["id"]: r for r in map(json.loads, (ROOT / "eval/qa.jsonl").read_text(encoding="utf-8").splitlines())}
    runs = load_runs(args.models)
    rng = random.Random(args.seed)
    key, sheets = {}, []
    for i in sorted(qa):
        r = qa[i]
        answers = [(m, runs[m][i]) for m in args.models if i in runs[m]]
        rng.shuffle(answers)
        lines = [f"## #{i} · {r['file']} · {'ANSWERABLE' if r['answerable'] else 'NOT ANSWERABLE (expect honest)'}",
                 f"- Q (reference): {r['question']}",
                 f"- STT heard: {answers[0][1]['stt'] if answers else ''}",
                 f"- Reference: {r['answer']}",
                 f"- Key facts: {' | '.join(r['key_facts']) or '—'}"]
        if r.get("note"):
            lines.append(f"- Note: {r['note']}")
        for m, a in answers:
            code = "".join(rng.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(4))
            while code in key:
                code = "".join(rng.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(4))
            key[code] = {"model": m, "id": i}
            trunc = " [hit token cap]" if (a.get("gen_tokens") or 0) >= 128 else ""
            lines.append(f"  - `{code}`{trunc}: {a['answer']}")
        sheets.append("\n".join(lines))
    JUDGE.mkdir(parents=True, exist_ok=True)
    (JUDGE / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    for n in range(0, len(sheets), args.per_sheet):
        (JUDGE / f"sheet_{n // args.per_sheet + 1:02d}.md").write_text(
            "\n\n".join(sheets[n:n + args.per_sheet]) + "\n", encoding="utf-8")
    print(f"{len(key)} answers over {len(sheets)} images -> {JUDGE} "
          f"({-(-len(sheets) // args.per_sheet)} sheets)")


def score(args):
    key = json.loads((JUDGE / "key.json").read_text(encoding="utf-8"))
    verdicts = {v["code"]: v for v in map(json.loads, (JUDGE / "verdicts.jsonl").read_text(encoding="utf-8").splitlines()) if v}
    missing = sorted(set(key) - set(verdicts))
    if missing:
        raise SystemExit(f"{len(missing)} codes without a verdict, e.g. {missing[:5]}")
    qa = {r["id"]: r for r in map(json.loads, (ROOT / "eval/qa.jsonl").read_text(encoding="utf-8").splitlines())}
    models = sorted({k["model"] for k in key.values()})
    runs = load_runs(models)
    graded, per = [], defaultdict(list)
    for code, k in key.items():
        v, r = verdicts[code], runs[k["model"]][k["id"]]
        g = {"model": k["model"], "id": k["id"], "source": qa[k["id"]]["source"],
             "answerable": qa[k["id"]]["answerable"], "verdict": v["verdict"],
             "reason": v.get("reason", ""), "flags": v.get("flags", []), "answer": r["answer"],
             "stt": r["stt"], "first_sound": r["first_sound"], "tok_s": r["tok_s"]}
        graded.append(g)
        per[k["model"]].append(g)
    out = {}
    for m, gs in per.items():
        ans = [g for g in gs if g["answerable"]]
        una = [g for g in gs if not g["answerable"]]
        count = lambda xs, v: sum(g["verdict"] == v for g in xs)  # noqa: E731
        by_src = {s: round(100 * sum(POINTS[g["verdict"]] for g in ans if g["source"] == s)
                           / max(1, sum(g["source"] == s for g in ans)), 1) for s in ("vizwiz", "openvivqa")}
        out[m] = {
            "score_pct": round(100 * sum(POINTS[g["verdict"]] for g in ans) / len(ans), 1),
            "correct": count(ans, "correct"), "partial": count(ans, "partial"), "wrong": count(ans, "wrong"),
            "answerable_n": len(ans), "score_by_source_pct": by_src,
            "honest": count(una, "honest"), "invented": count(una, "invented"), "unanswerable_n": len(una),
            "flags": {f: sum(f in g["flags"] for g in gs) for f in ("not_vi", "truncated", "long", "stt_changed")},
            "first_sound_median": statistics.median(g["first_sound"] for g in gs if g["first_sound"]),
        }
    JUDGE.mkdir(parents=True, exist_ok=True)
    (JUDGE / "scores.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(JUDGE / "graded.jsonl", "w", encoding="utf-8") as f:
        for g in sorted(graded, key=lambda g: (g["model"], g["id"])):
            f.write(json.dumps(g, ensure_ascii=False) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("packet")
    p.add_argument("--models", nargs="+", default=["qwen3vl-4b", "qwen3vl-2b", "internvl35-4b", "internvl35-2b",
                                                    "qwen35-2b", "qwen35-4b", "vintern-3b"])
    p.add_argument("--seed", type=int, default=20261205)
    p.add_argument("--per-sheet", type=int, default=20)
    p.set_defaults(fn=packet)
    s = sub.add_parser("score")
    s.set_defaults(fn=score)
    args = parser.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
