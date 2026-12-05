# XEye evaluation set

100 photos, one spoken Vietnamese question each, with a reference answer — used to measure the
AI pipeline end to end on the board (speed and correctness).

| Source | Images | What it tests | Licence |
|---|---|---|---|
| [VizWiz-Caps](https://huggingface.co/datasets/lmms-lab/VizWiz-Caps) val shard 0 | 50 (25 with text) | Photos taken by blind users: blurry, badly framed, labels, medicine, screens. 9 are deliberately unanswerable ("too blurry") — the device should say so, not invent. | CC BY 4.0 |
| [OpenViVQA](https://huggingface.co/datasets/uitnlp/OpenViVQA-dataset) dev | 50 | Vietnamese scene text: signs, shops, phone numbers, prices. | MIT |

## Files

- `qa.jsonl` — one line per image: `id`, `file`, `source`, `question`, `answer`, `key_facts`,
  `answerable`, `note`. Questions and answers were drafted per photo, then checked against every
  photo by an independent reviewer; OpenViVQA's crowd-sourced answers were corrected where the
  photo disagreed (7), and four scene questions were replaced with reading questions.
- Not tracked (in `data/eval/`): the images and the recorded question audio.

## Rebuild

```bash
# images (deterministic selection) — needs the two dataset files in ~/datasets, see scripts/make_eval_set.py
python scripts/make_eval_set.py --src ~/datasets

# record the 100 spoken questions (one WAV per image, 16 kHz mono) — on a PC, or a phone with --https
python scripts/record_questions.py --qa eval/qa.jsonl --images data/eval/images --out data/eval/audio --https

# check every recording against its question with the STT model
python scripts/check_recordings.py --qa eval/qa.jsonl --audio data/eval/audio
```

## Scoring note

`key_facts` are the facts a correct answer must contain. Exact substring matching is too strict
for Vietnamese (e.g. "12 giờ" vs "12h", "hoa súng" vs "bông súng", "máy tính xách tay" vs
"laptop"), so they are meant as guidance for a judge that compares the device's answer with
`answer` and `key_facts`, not as literal strings to match.
