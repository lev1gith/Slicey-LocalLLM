# Alternative and larger models

Two questions: which model can replace Llama 3.2 3B, and do larger models do better than the 3–4B ones?

**Short answer:** Granite 4.0 Micro replaced Llama, but was too weak as well. A 12B model without skills did no better than the 4B models: 1 of 72 attempts passed. **Larger models haven't been tested with the skills library yet.**

## Replacing Llama 3.2 3B

| Model | Result with the skills library | Decision |
|---|---|---|
| Llama 3.2 3B | training 0/72, validation 2/24 | dropped: it mostly loops until the timeout |
| Granite 4.0 Micro (3B) | training 7/72, validation 5/24 | used in refinement round 4, then dropped: it often claims success after a broken script |

The work went on with qwen, nemotron and mistral. DeepSeek R1 8B and the coding model StarCoder2 7B were only loaded briefly in November 2026, without a benchmark run.

## Gemma 4 12B compared with Qwen 3.5 4B

Both **without skills**, on the same computer (M4, 16 GB), on the 16 test tasks with 3 attempts each:

| | Gemma 4 12B (QAT, Q4) | Qwen 3.5 4B (Q4) |
|---|---:|---:|
| Passed | 0/48 | 0/48 |
| Time limit per attempt | 450 s | 150 s |
| Timeouts | 42 | 47 |
| Writing speed (median) | 9.6 tokens/s | 20.2 tokens/s |
| Prompt reading speed (median) | 65 tokens/s | 148 tokens/s |

On the 8 validation tasks, Gemma passed 1 of 24 (task 02, a simple loading task). For comparison, Qwen **with** skills (`skills-final`) passed 22/48 on the test tasks.

## Why the larger model wasn't better

- **It doesn't know Slicer's Python functions either.** Like the small models, it makes them up (`slicer.util.load_nrrd`, `slicer.io`, `slicer.modules.volume_loading`). Calls to things that don't exist are by far its most common error. Size alone doesn't add this knowledge; the skills do.
- **It's slow on this computer:** about half Qwen's speed, so each failed try costs more time.
- **More time didn't help.** It had three times the usual limit, and still 65 of 72 attempts timed out. In none of those was the scene already right.

## What this doesn't show

- **Larger models with skills.** They might use the instructions better than a 4B model. This is the comparison that would really answer the question.
- **The 6–10B range.** Only a 12B model was benchmarked.
- **Faster hardware,** where the speed disadvantage would be smaller.

## Sources

- Gemma's runs: [`val/`](val) and [`test/`](test) in this folder, 23 December 2026
- Qwen's test runs: [`part3/no_skills`](../part3/no_skills/test_runs) and [`part3/final_skills`](../part3/final_skills/test_runs)
- Llama and Granite: [`refinement_summary.md`](../part2/refinement_summary.md) and `part2/round1`
- Speeds: LM Studio's logs of 13 December (Qwen) and 23 December (Gemma), not in this repo
