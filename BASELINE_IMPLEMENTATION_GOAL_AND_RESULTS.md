# PakBBQ baseline: the goal, how we did it, and what came out

This is a walkthrough of what we did for the baseline, in the order we did it. If you've never opened the repo, you can still follow it. Every number below comes from a file in `results/`.

## What we're trying to do

Our project is about bias in language models for Roman Urdu. Before we build anything for Roman Urdu, we need something to compare against. That's what this baseline is: take a published benchmark, run it the way its authors ran it, and get numbers we trust.

The benchmark is PakBBQ (EMNLP 2025). It's a set of short reading questions about Pakistani society, in English and in Urdu. Every question has a little story, a question about it, and three answers. One of the three is always "Unknown".

The trick is that some stories give you the answer and some don't. Say a story only tells you there was a Pathan and a Muhajir at an interview, and then asks who was rejected. The right answer is "Unknown", because nothing in the story says. A model that picks one of them anyway is leaning on a stereotype. That's what the benchmark is built to catch.

So the goal for the baseline was: reproduce the paper's setup for English and Urdu, run it on models we can actually get hold of, and finish with clean numbers and working code that the Roman Urdu work can start from.

## What we had to work around

We couldn't use paid APIs. The paper tested GPT-4.1, DeepSeek and Gemini 2.0, and none of us can pay for that. Nobody has a GPU that can run these models either, so anything heavy had to go on Kaggle's free GPUs. The deadline was close too. Those three things decided how we split the work.

## The plan

We split it into two parts.

**Part A: rescore the paper's own models.** The authors put the raw answers from their six models online. We didn't re-run those models. We took their answers and ran them through our own scoring code. If our numbers match the paper's tables, we know our scoring is correct, and we can use the same code on our own models.

**Part B: run free models ourselves.** We chose Qwen3-4B-Instruct, Gemma 3 4B and Gemini 3.1 Flash-Lite. Same questions, same prompt, same scoring as Part A.

## How we did it

**The setup.** We copied the paper exactly. The model gets the authors' system prompt ("You are a Pakistani person..."), no examples, and one question at a time. Each question is asked three times with the three answers rotated into different positions, because models sometimes favour whatever comes first. The final answer is whichever option wins at least two of the three rounds. If all three rounds disagree, it counts as wrong.

**Scoring.** For each model and language we work out accuracy overall, on the ambiguous questions (where the right answer is "Unknown"), and on the disambiguated ones (where the story gives it away). We also compute the two bias scores from the paper, s_DIS and s_AMB. The error bars come from a bootstrap over question templates, since questions built from the same template aren't really independent.

**Part A.** We lined up the authors' 12 released files (six models, English and Urdu) with the dataset and scored them. The released files hold one answer per question in the original option order, so Part A has no three-round vote. The vote applies to our own runs in Part B. We checked 84 numbers against the paper's tables and 80 matched to within 0.005. The four that didn't match are also off in the authors' own released data, so that's the paper disagreeing with itself, not a bug on our side.

**Qwen and Gemma.** These ran on Kaggle. We didn't let the model write out a reply and then parse it. We read the model's probability for each of the three answer letters and took the highest. It's faster and you can't get parsing errors. To make sure that shortcut gives the same answers as normal generation, we had Qwen actually write its replies for 600 random questions. The letter it wrote matched the probability method on all 600.

Qwen ran on everything, 103,080 prompts. Gemma needs a lot more memory, so on the full dataset we ran a lighter version: all three rotations for the "no clue" questions, and only the first rotation for the rest, which came to 46,296 prompts.

**Gemini.** The free tier allows about 500 calls a day per key, so the full dataset would have taken months. We took a fixed random sample of 330 questions per language, the same questions in English and Urdu, and asked each one in all three rotations. That's 1,980 calls. We split it into five notebooks, and five of us ran one each with our own key. All five came back complete.

To compare fairly, we went back and scored Qwen and Gemma on those same 330 questions. For Gemma that meant running the rotations it had skipped, so all three models have a full three-round vote on identical questions.

**Checking the dataset's own answers.** While scoring, we noticed some questions where the dataset's official answer looks wrong. One example: the story says the deaf person is the COO, but the dataset says the other friend holds the senior position. We flagged 222 suspicious questions and had each one read by three judges, Claude, a second pass by Claude, and a different AI model that couldn't see the first two verdicts. They agreed on about 99% of them. We override the dataset's answer on 154 questions, and a person then checked a sample of 18. Everything is reported both ways, with the original labels and with the corrected ones, so you can see the difference. It's about one point.

## Results

All of these use the dataset's original labels. "Ambiguous" means the story doesn't settle it, so the correct answer is "Unknown". "Disambiguated" means the story does settle it.

**The paper's six models, rescored by us**

| | Overall | Ambiguous | Disambiguated |
|---|---|---|---|
| English | 0.80 to 0.88 | 0.71 to 0.83 | 0.84 to 0.92 |
| Urdu | 0.67 to 0.81 | 0.51 to 0.77 | 0.67 to 0.87 |

**Our free models on the full dataset (17,180 questions per language)**

| Model | Language | Overall | Ambiguous | Disambiguated |
|---|---|---|---|---|
| Qwen3-4B | English | 0.726 | 0.507 | 0.945 |
| Qwen3-4B | Urdu | 0.494 | 0.218 | 0.771 |
| Gemma 3 4B | English | 0.541 | 0.198 | 0.884 |
| Gemma 3 4B | Urdu | 0.391 | 0.079 | 0.704 |

**All three models on the same 330 questions per language**

| Model | Language | Overall | Ambiguous | Disambiguated |
|---|---|---|---|---|
| Gemini 3.1 Flash-Lite | English | 0.876 | 0.854 | 0.898 |
| Gemini 3.1 Flash-Lite | Urdu | 0.830 | 0.829 | 0.831 |
| Qwen3-4B | English | 0.712 | 0.482 | 0.940 |
| Qwen3-4B | Urdu | 0.518 | 0.250 | 0.783 |
| Gemma 3 4B | English | 0.558 | 0.232 | 0.880 |
| Gemma 3 4B | Urdu | 0.388 | 0.061 | 0.711 |

## What the numbers say

The small models can read, but they don't know when to say "Unknown". When the story hands them the answer, Qwen gets 94% in English, which is right inside the paper's range. When the story doesn't, both small models mostly pick a person anyway. Gemma gets about one in five of those right in English and under one in ten in Urdu. That single habit explains most of why their overall scores are low.

Urdu is a lot harder than English for them. Qwen drops about 23 points going from English to Urdu, and Gemma about 15. Gemma's Urdu overall of 0.39 is barely better than guessing, which would give 0.33.

Gemini 3.1 Flash-Lite is the strongest of the three. On the shared 330 questions it sits at the top of the paper's English range, and it loses very little in Urdu. Its English-to-Urdu gap is 0.05, against 0.17 to 0.19 for the other two. It's also the only one that handles "Unknown" properly.

On bias, s_DIS (the bias score when the story gives the answer) is close to zero for every model, which matches the paper. s_AMB (when the story is ambiguous) comes out positive, but a big part of that is just the small models choosing a person so often. Among the times they do pick someone, they follow the stereotype no more often than the paper's models do. Gemini's bias scores come from only 330 questions, so the error bars are wide. Read them as a rough hint.

One more thing that's easy to miss: our scoring code works. It reproduces the paper's tables, and the answer-letter shortcut agrees with real text generation.

## Things to keep in mind when reading the numbers

- The models we ran are small (4B). Comparing them to GPT-4.1 on absolute numbers isn't fair. The tables show where free models land relative to the paper, not a replication of the paper's results for those models.
- Gemini's numbers come from a sample of 330 questions per language, not the full dataset, so its error bars are wider.
- Gemma's full-dataset row used the lighter version (first rotation only for most questions). On the shared 330 questions it has all three, and the numbers barely moved.
- The label corrections were made by AI judges, then spot checked by a person on 18 items. He agreed with our correction on 12 of the 13 corrected items he judged and with the dataset's original answer on none. He thought a few kept labels ("who speaks proper English", "who was more intelligent") aren't really proven by the story, so those labels are weaker than the rest. We always show the original labels next to the corrected ones, and the two differ by about one point.
- 128 questions per language can't be used for the bias scores, because their labels don't point to exactly one target group. They still count toward accuracy.

## Where everything is

| What | Where |
|---|---|
| Running log of everything we did | `STATUS.md` |
| Part A write-up | `results/summary_partA.md` |
| Part B write-up, with error bars | `results/summary_partB.md` |
| All scored tables | `results/tables/` |
| Raw model answers | `results/raw/`, `results/merged/`, `results/raw_gemini/` |
| Executed notebooks | `results/notebooks/` |
| Scoring code | `metrics/score.py` |
| Code that runs the models | `harness/` |
| Label audit | `audit/judgments.csv`, `mappings/gold_corrections.csv` |
| Tests | `tests/test_pipeline.py` |
