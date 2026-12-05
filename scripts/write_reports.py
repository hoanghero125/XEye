"""Write the evaluation reports as Markdown: one per model plus the conclusion.

    python scripts/write_reports.py        # after eval_judge.py score and build_report.py

Reads data/eval/report/site/data.json (built by build_report.py: runs, verdicts, notes) and writes
docs/re-act/eval/<model>.md and docs/re-act/eval/README.md (the conclusion). Photos are referred to by
number; the files are in data/eval/images (local only, not in git) and in the web report.
"""
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "re-act" / "eval"
DATA = ROOT / "data" / "eval" / "report" / "site" / "data.json"
VLAB = {"correct": "Correct", "partial": "Partial", "wrong": "Wrong", "honest": "Honest", "invented": "Invented"}


def cell(s):
    return str(s if s is not None else "").replace("|", "\\|").replace("\n", " ")


def f1(v):
    return "n/a" if v is None else f"{v:.1f}"


def f2(v):
    return "n/a" if v is None else f"{v:.2f}"


def median(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None


def model_report(m, rows, items, budget):
    s, sc, n = m["summary"], m.get("scores") or {}, m.get("notes") or {}
    prefill = median(r.get("prefill_ms") for r in rows)
    over = sum(1 for r in rows if (r.get("first_sound") or 0) > budget)
    L = [f"# {m['name']} on the Orange Pi 5", ""]
    if n.get("headline"):
        L += [f"**{n['headline']}**", ""]
    L += ["[Back to the conclusion](README.md)", "",
          "| | |", "|---|---|",
          f"| Build | {m['build']} |", f"| License | {m['license']} |",
          f"| Size | {m['params']}B parameters |", ""]
    L += ["## Results", "",
          "| Measure | Value |", "|---|---|",
          f"| Graded score (correct = 1, partial = 0.5) | **{f1(sc.get('score_pct'))}%** |",
          f"| Correct / partial / wrong (of {sc.get('answerable_n', '?')} answerable) | "
          f"{sc.get('correct', '?')} / {sc.get('partial', '?')} / {sc.get('wrong', '?')} |",
          f"| Honest / invented (of {sc.get('unanswerable_n', '?')} unreadable) | "
          f"{sc.get('honest', '?')} / {sc.get('invented', '?')} |"]
    if sc.get("score_by_source_pct"):
        L.append(f"| Score on VizWiz / OpenViVQA | {f1(sc['score_by_source_pct'].get('vizwiz'))}% / "
                 f"{f1(sc['score_by_source_pct'].get('openvivqa'))}% |")
    if sc.get("flags"):
        fl = sc["flags"]
        L.append(f"| Flags: not Vietnamese / truncated / too long | {fl.get('not_vi', 0)} / "
                 f"{fl.get('truncated', 0)} / {fl.get('long', 0)} |")
    L += ["", "## Speed and resources", "",
          "| Measure | Value |", "|---|---|",
          f"| Time to first sound, median / p90 | **{f2(s.get('first_sound_median'))} s** / {f2(s.get('first_sound_p90'))} s |",
          f"| Questions over the {budget:.0f} s budget | {over} of {len(rows)} |",
          f"| Vision encoder, median | {f2(s.get('t_vision_median'))} s |",
          f"| Prefill, median | {f2(prefill / 1000 if prefill else None)} s |",
          f"| Decode speed, median | {f1(s.get('tok_s_median'))} tokens/s |",
          f"| Answer length, median | {f1(s.get('gen_tokens_median'))} tokens |",
          f"| Piper real-time factor, median | {f2(s.get('rtf_median'))} |",
          f"| Peak RAM (whole process) | {f1(s.get('peak_mem_gb'))} GB |",
          f"| Highest SoC temperature | {f1(s.get('max_temp_c'))} °C |", ""]
    if n.get("summary") or n.get("body"):
        L += ["## Findings", ""]
        if n.get("summary"):
            L += [n["summary"], ""]
        for p in n.get("body", []):
            L += [p, ""]
    bad = [r for r in rows if r.get("verdict") in ("wrong", "invented")]
    if bad:
        L += [f"## Wrong and invented answers ({len(bad)})", "",
              "| # | Question | Answer | Verdict | Why |", "|---|---|---|---|---|"]
        for r in bad:
            q = items[r["id"]]
            L.append(f"| {r['id']} | {cell(q['question'])} | {cell(r['answer'])} | "
                     f"{VLAB[r['verdict']]} | {cell(r.get('reason'))} |")
        L.append("")
    L += ["## All 100 answers", "",
          "| # | Question (heard as) | Reference | Answer | Verdict | First sound |", "|---|---|---|---|---|---|"]
    for r in rows:
        q = items[r["id"]]
        heard = "" if r["stt"].strip().rstrip("?").lower() == q["question"].strip().rstrip("?").lower() \
            else f" (heard: {cell(r['stt'])})"
        L.append(f"| {r['id']} | {cell(q['question'])}{heard} | {cell(q['answer'])} | "
                 f"{cell(r['answer'])} | {VLAB.get(r.get('verdict'), '')} | {f2(r.get('first_sound'))} s |")
    return "\n".join(L) + "\n"


def conclusion(d):
    C, budget = d.get("conclusion", {}), d["budget_s"]
    ms = sorted(d["models"], key=lambda m: -((m.get("scores") or {}).get("score_pct") or -1))
    by = {m["key"]: m for m in ms}
    pick = by.get(C.get("pick"))
    L = ["# XEye vision-language models on the Orange Pi 5: conclusion", ""]
    if C.get("headline"):
        L += [f"**{C['headline']}**", ""]
    if C.get("summary"):
        L += [C["summary"], ""]
    L += ["## Ranking", "",
          "| Model | Score | Correct / partial / wrong | Honest / invented | First sound (median / p90) | "
          "Vision | Decode | Peak RAM | License | Report |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for m in ms:
        s, c = m["summary"], m.get("scores") or {}
        name = f"**{m['name']}** (pick)" if pick and m["key"] == pick["key"] else m["name"]
        L.append(f"| {name} | {f1(c.get('score_pct'))}% | {c.get('correct')} / {c.get('partial')} / {c.get('wrong')} | "
                 f"{c.get('honest')} / {c.get('invented')} | {f2(s['first_sound_median'])} / {f2(s['first_sound_p90'])} s | "
                 f"{f2(s['t_vision_median'])} s | {f1(s['tok_s_median'])} tok/s | {f1(s['peak_mem_gb'])} GB | "
                 f"{m['license']} | [{m['key']}.md]({m['key']}.md) |")
    L += ["", f"Score counts correct as 1 and partial as 0.5 over the answerable photos. Honest / invented count "
          f"the unreadable photos (the safe answer is to say so). The first-sound budget is {budget:.0f} s.", ""]
    for title, key in (("Why this pick", "why"), ("Caveats", "caveats"), ("Next steps", "next")):
        if C.get(key):
            L += [f"## {title}", ""]
            L += ([p + "\n" for p in C[key]] if key == "why" else [f"- {p}" for p in C[key]] + [""])
    L += ["## How the test was run", "",
          "- **Photos and questions:** 100 photos, 50 from VizWiz (taken by blind people) and 50 from OpenViVQA "
          "(Vietnamese street and shop scenes). Each has one Vietnamese question and one reference answer "
          "(`eval/qa.jsonl`); 9 VizWiz photos cannot be read and expect an honest answer.",
          "- **Questions were spoken:** each question was recorded by voice and fed through speech-to-text "
          "(ZipFormer-150M, WER 3.3%), so the models answer what the board heard.",
          "- **Full chain on the board:** Orange Pi 5 (RK3588, 8 GB), clocks locked (NPU 1 GHz). Speech-to-text runs "
          "while the vision encoder reads the photo; the language model streams into Piper TTS (Minh Anh voice) "
          "sentence by sentence. Time to first sound is measured from the end of the question.",
          "- **Same settings for every model:** greedy decoding (top_k 1), context 1024, same system prompt, "
          "cooldown between runs, nothing else running.",
          "- **Blind grading:** answers were shuffled per photo under random codes and graded against the photo "
          "and the reference with the rubric in `eval/GRADING.md` by five separate AI graders (Claude), one per 20 "
          "photos, single pass; model names were joined back only after grading. The photos where the two leading "
          "candidates disagreed were re-checked by hand against the image (2 of 700 verdicts changed).",
          "- **Significance:** score gaps were tested with a paired bootstrap over the 91 answerable photos.", ""]
    return "\n".join(L) + "\n"


def main():
    d = json.loads(DATA.read_text(encoding="utf-8"))
    items = {q["id"]: q for q in d["items"]}
    OUT.mkdir(parents=True, exist_ok=True)
    for m in d["models"]:
        (OUT / f"{m['key']}.md").write_text(model_report(m, d["answers"][m["key"]], items, d["budget_s"]), encoding="utf-8")
    (OUT / "README.md").write_text(conclusion(d), encoding="utf-8")
    print(f"{len(d['models']) + 1} reports -> {OUT}")


if __name__ == "__main__":
    main()
