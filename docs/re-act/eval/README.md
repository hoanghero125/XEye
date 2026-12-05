# XEye vision-language models on the Orange Pi 5: conclusion

**Run Qwen3-VL-2B: the fastest model, inside the 7 s budget on every question, and statistically tied with the best on answer quality.**

Qwen3-VL-2B answers in 3.8 s (median) and never went over 7 s in 100 questions. Its graded score (58.8%) is not statistically different from the three other Qwen models (60.4% to 65.9%), and all four Qwens clearly beat Vintern-3B and both InternVL3.5 models.

## Ranking

| Model | Score | Correct / partial / wrong | Honest / invented | First sound (median / p90) | Vision | Decode | Peak RAM | License | Report |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.5-4B | 65.9% | 42 / 36 / 13 | 8 / 1 | 13.14 / 14.80 s | 1.99 s | 5.2 tok/s | 7.5 GB | Apache-2.0 | [qwen35-4b.md](qwen35-4b.md) |
| Qwen3.5-2B | 62.6% | 42 / 30 / 19 | 4 / 5 | 6.20 / 7.01 s | 1.94 s | 12.7 tok/s | 4.9 GB | Apache-2.0 | [qwen35-2b.md](qwen35-2b.md) |
| Qwen3-VL-4B | 60.4% | 36 / 38 / 17 | 9 / 0 | 6.47 / 8.12 s | 2.12 s | 6.3 tok/s | 7.6 GB | Apache-2.0 | [qwen3vl-4b.md](qwen3vl-4b.md) |
| **Qwen3-VL-2B** (pick) | 58.8% | 36 / 35 / 20 | 7 / 2 | 3.76 / 4.45 s | 1.63 s | 14.2 tok/s | 5.1 GB | Apache-2.0 | [qwen3vl-2b.md](qwen3vl-2b.md) |
| InternVL3.5-2B | 48.4% | 29 / 30 / 32 | 3 / 6 | 5.44 / 6.02 s | 2.49 s | 14.1 tok/s | 4.9 GB | Apache-2.0 | [internvl35-2b.md](internvl35-2b.md) |
| Vintern-3B-beta | 48.4% | 30 / 28 / 33 | 8 / 1 | 6.98 / 7.92 s | 2.53 s | 8.2 tok/s | 6.0 GB | Non-commercial | [vintern-3b.md](vintern-3b.md) |
| InternVL3.5-4B | 47.3% | 28 / 30 / 33 | 1 / 8 | 11.16 / 12.39 s | 5.35 s | 6.5 tok/s | 7.0 GB | Apache-2.0 | [internvl35-4b.md](internvl35-4b.md) |

Score counts correct as 1 and partial as 0.5 over the answerable photos. Honest / invented count the unreadable photos (the safe answer is to say so). The first-sound budget is 7 s.

## Why this pick

Quality: the four Qwen models are tied. A paired bootstrap over the 91 answerable photos puts Qwen3.5-2B 3.8 points above Qwen3-VL-2B with a 95% interval of -3.8 to +11.5, and Qwen3-VL-4B 1.6 points above it (-4.9 to +8.2). Only Qwen3.5-4B is borderline better (+7.1, interval 0.0 to +14.8), and it takes 13 s to speak. Every Qwen beats Vintern-3B and both InternVL3.5 models by 10 to 19 points, with intervals well clear of zero.

Speed: with quality tied, speed decides. Qwen3-VL-2B gives first sound in 3.8 s (p90 4.5 s) and is under 7 s on all 100 questions. Qwen3.5-2B needs 6.2 s and misses the budget on 11 questions, Qwen3-VL-4B needs 6.5 s and misses on 27, and Qwen3.5-4B misses on all 100.

Safety on unreadable photos: on the 9 photos that cannot be read, Qwen3-VL-2B invented an answer twice; Qwen3.5-2B did so 5 times, including guessing paracetamol and aspirin for an unreadable medicine bottle. Nine photos are too few to rank models on this, but it points the same way.

Resources: Qwen3-VL-2B peaks at 5.1 GB of the board's 8 GB and stayed below 80 °C, which leaves room for the camera, speech and the server. The 4B models use 7 to 7.6 GB.

Runner-up: Qwen3.5-2B (our own conversion). It reads Vietnamese signs and Windows screens slightly better, but its 2.5 s prefill, three times Qwen3-VL-2B's, keeps it near the edge of the budget, and it guesses more on unreadable photos.

## Caveats

- 100 photos is a small test: one photo is about 1.1 points of score, so differences under roughly 8 points between two models are within noise.
- Grading was done by five separate AI graders (Claude), one per batch of 20 photos, blind to model names, single pass, with no second grader to measure agreement. Every grader saw all seven models on the same photos, so a strict or lenient grader affects all models alike. I checked the photos where the two leading candidates disagreed and changed 2 of the 700 verdicts (photo 1, where a faint line of text is in fact readable).
- The reference answers were also written with AI help and checked by hand; a few are stricter than the photo warrants.
- Speech-to-text changed the meaning of 4 questions for every model (same audio); those answers are flagged but graded against the original question.
- Five runs were made in the lab and the last two (Qwen3.5-4B, Vintern-3B) at home, where the board ran hotter (up to 89 °C). Temperatures are not comparable across those runs. Only Qwen3.5-4B slowed down during its run.
- Vintern-3B was fed one 448x448 tile; its published scores use up to 4 tiles. Qwen3.5-2B, Qwen3.5-4B and Vintern-3B are our own conversions calibrated on the toolkit's 20 bundled English samples; the other four are community prebuilt files.
- Common failures for every model: phone numbers, addresses, expiry dates and small print. At 448x448 the vision encoder cannot resolve small text, so these limits are shared, not model-specific.

## Next steps

- Build the Phase 2 server around Qwen3-VL-2B.
- Start the vision encoder when the button is pressed, while the user is still speaking. Expected to hide about 1.6 s of the wait; not yet measured.
- Improve small-text questions: try a second, zoomed crop or a higher input resolution for questions about text, numbers and addresses.
- Reduce invented answers with a system prompt that tells the model to say when it cannot read something, then re-test on the 9 unreadable photos plus new ones.
- Distil Qwen3-VL-2B on Vietnamese photo questions answered by a larger teacher model (keep these 100 photos out of training), and re-run this test to measure the gain.
- Grow the test set (300+ photos) so smaller quality differences can be measured.

## How the test was run

- **Photos and questions:** 100 photos, 50 from VizWiz (taken by blind people) and 50 from OpenViVQA (Vietnamese street and shop scenes). Each has one Vietnamese question and one reference answer (`eval/qa.jsonl`); 9 VizWiz photos cannot be read and expect an honest answer.
- **Questions were spoken:** each question was recorded by voice and fed through speech-to-text (ZipFormer-150M, WER 3.3%), so the models answer what the board heard.
- **Full chain on the board:** Orange Pi 5 (RK3588, 8 GB), clocks locked (NPU 1 GHz). Speech-to-text runs while the vision encoder reads the photo; the language model streams into Piper TTS (Minh Anh voice) sentence by sentence. Time to first sound is measured from the end of the question.
- **Same settings for every model:** greedy decoding (top_k 1), context 1024, same system prompt, cooldown between runs, nothing else running.
- **Blind grading:** answers were shuffled per photo under random codes and graded against the photo and the reference with the rubric in `eval/GRADING.md` by five separate AI graders (Claude), one per 20 photos, single pass; model names were joined back only after grading. The photos where the two leading candidates disagreed were re-checked by hand against the image (2 of 700 verdicts changed).
- **Significance:** score gaps were tested with a paired bootstrap over the 91 answerable photos.

