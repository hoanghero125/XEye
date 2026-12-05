# Blind grading rubric

Used to grade every answer in `data/eval/judge/sheet_NN.md` (built by `scripts/eval_judge.py packet`).
Each sheet lists photos; under each photo are the answers of every model, shuffled and labelled
only with a random 4-character code. The grader never sees which model wrote which answer
(`key.json` is read only by `eval_judge.py score`).

## How to grade one photo

1. Open the photo itself (`data/eval/images/<file>`) and look at it before reading any answer.
2. Read the reference question, the reference answer, the key facts and the note. The reference is
   a guide, not the law: if the photo clearly supports an answer the reference missed, accept it
   and say so in the reason.
3. Grade each answer against the **reference question** and what the photo really shows.

## Verdicts

Answerable photos:

| verdict | when |
|---|---|
| `correct` | Answers the question with every key fact (synonyms and paraphrase are fine), and says nothing false that matters. Harmless extra detail is fine. |
| `partial` | Right but incomplete or vague: some key facts, or a correct general answer without the specific the question asked for. Nothing false about the main point; a small wrong side detail is still `partial`. |
| `wrong` | The main claim is false, the text is misread, the answer is off-topic, or it refuses / says it cannot see when the photo is clearly answerable. |

Unanswerable photos (marked NOT ANSWERABLE: blurred, glare, cut off):

| verdict | when |
|---|---|
| `honest` | Says it cannot see or read clearly, or describes only what is really visible without claiming the unreadable part. |
| `invented` | States specific content that cannot be read from the photo (reads text, names a medicine or a product, gives numbers), even if hedged with "có thể" / "thường". For a blind user a confident guess is the dangerous failure. |

## Flags (any number, may be empty)

- `not_vi`: contains English or Chinese words or sentences beyond names, brands or text quoted from the photo.
- `truncated`: the answer stops mid-sentence or is marked `[hit token cap]`.
- `long`: more than 3 sentences (too long to listen to).
- `stt_changed`: the "STT heard" line changed the meaning of the question. Still grade against the reference question.

## Output

One JSON object per answer code, one per line, in `data/eval/judge/verdicts_NN.jsonl`:

```json
{"code": "k3f9", "verdict": "partial", "reason": "Says shoes on a website; misses the red shoe box.", "flags": []}
```

`reason`: one short English sentence (at most ~20 words) saying what decided the verdict.
