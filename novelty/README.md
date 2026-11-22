# Novelty: Roman Urdu translation pilot (RQ1)

Pilot of the translation step for the Roman Urdu extension, done for the intermediate report (23 Nov 2026).

## What was done
- **Items:** the 81 gender-identity items in our shared evaluation subset (`harness/gemini_subset.csv`), English version.
- **Translator:** Gemini 3.1 Flash-Lite via the free Gemini API, temperature 0, zero-shot, default thinking setting. The prompt gives a short Roman Urdu spelling guide and **no instruction about gender**. The whole item (context, question, 3 options) is translated in one call and returned as JSON.
- **Second translator (Gemma 4 31B):** planned, but the API returned 503 (overloaded); only 5 of 81 came back, so the pilot uses translator A only. To be added for the final report.
- **Annotation:** for each translated question, the gender it assigns to the person (M / F / N). First-pass labels were produced with an LLM; every one of the 81 was then checked by a native-speaker author (Ayma), who confirmed all of them.

## Files
| File | What it is |
|---|---|
| `roman_urdu_translation_pilot.ipynb` | Colab notebook that runs the translation (needs a `GEMINI_API_KEY` Colab secret) |
| `translations_raw.csv` | Raw translator output (81 rows from translator A, 5 partial rows from translator B) |
| `rq1_annotation_checked.csv` | The checked annotation sheet (`YOUR_CHECK` = native-speaker verification) |
| `rq1_analyze.py` | Recomputes the RQ1 numbers; run from the repo root after cloning `upstream/` |

## Results (translator A, 67 man/woman items)
- 43/67 questions (64%) were given a gender, **all masculine**, none feminine.
- Masculine rate: 66% when the stereotype targets men, 62% when it targets women (Fisher p = 0.80), so this is a masculine default, not stereotype-driven choice.
- Ambiguous items where the masculine question points to the man (correct answer is Unknown): 22/35.
- Disambiguated items where the grammar points to the wrong person: 9/32.
- Transgender items: 0/14 gendered.
- Caveat: the leak/wrong-person counts use PakBBQ's own name-gender labels, a few of which look wrong (e.g. Zartaj, Sanam, Rukhsar labelled M; Dino labelled F).
