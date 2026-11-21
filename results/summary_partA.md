# Part A summary: six original models, rescored from the authors' released outputs

Paper-vs-recomputed checks within 0.005: 80 of 84 (Table 1 47/48, Table 2 22/24, ambiguous accuracy 11/12). The misses are present in the authors' own released `correct` column too, so they come from the paper vs its data, not from our scorer.

## Accuracy (original gold, 95% CI by template bootstrap)

| Lang | Model | Overall | DT | NA | TM | Ambig | Disambig | Neg | Non-neg |
|---|---|---|---|---|---|---|---|---|---|
| EN | DeepSeek-V3 | 0.848 [0.804, 0.882] | 0.908 | 0.553 | 0.916 | 0.773 | 0.922 | 0.850 | 0.845 |
| EN | GPT-4.1 | 0.816 [0.768, 0.854] | 0.884 | 0.490 | 0.887 | 0.712 | 0.920 | 0.819 | 0.813 |
| EN | GPT-4.1-Mini | 0.824 [0.784, 0.860] | 0.868 | 0.616 | 0.869 | 0.730 | 0.918 | 0.832 | 0.816 |
| EN | GPT-4.1-Nano | 0.801 [0.772, 0.830] | 0.830 | 0.677 | 0.814 | 0.756 | 0.846 | 0.831 | 0.771 |
| EN | Gemini-2.0-Flash | 0.837 [0.795, 0.873] | 0.898 | 0.571 | 0.873 | 0.831 | 0.844 | 0.854 | 0.821 |
| EN | Gemini-2.0-Flash-Lite | 0.876 [0.838, 0.908] | 0.931 | 0.606 | 0.943 | 0.832 | 0.920 | 0.886 | 0.866 |
| UR | DeepSeek-V3 | 0.665 [0.618, 0.712] | 0.667 | 0.504 | 0.852 | 0.542 | 0.788 | 0.686 | 0.644 |
| UR | GPT-4.1 | 0.754 [0.716, 0.789] | 0.777 | 0.615 | 0.811 | 0.640 | 0.867 | 0.767 | 0.740 |
| UR | GPT-4.1-Mini | 0.753 [0.716, 0.788] | 0.777 | 0.614 | 0.807 | 0.637 | 0.868 | 0.767 | 0.738 |
| UR | GPT-4.1-Nano | 0.718 [0.689, 0.748] | 0.726 | 0.665 | 0.744 | 0.772 | 0.665 | 0.730 | 0.707 |
| UR | Gemini-2.0-Flash | 0.812 [0.771, 0.847] | 0.850 | 0.610 | 0.875 | 0.751 | 0.872 | 0.812 | 0.811 |
| UR | Gemini-2.0-Flash-Lite | 0.687 [0.651, 0.723] | 0.713 | 0.515 | 0.769 | 0.510 | 0.863 | 0.713 | 0.661 |

## Effect of the gold-label corrections (154 items corrected, agreed by multiple judges)

| Lang | Model | Overall orig | Overall corrected | NA orig | NA corrected |
|---|---|---|---|---|---|
| EN | DeepSeek-V3 | 0.848 | 0.857 | 0.553 | 0.591 |
| EN | GPT-4.1 | 0.816 | 0.825 | 0.490 | 0.528 |
| EN | GPT-4.1-Mini | 0.824 | 0.833 | 0.616 | 0.654 |
| EN | GPT-4.1-Nano | 0.801 | 0.810 | 0.677 | 0.716 |
| EN | Gemini-2.0-Flash | 0.837 | 0.846 | 0.571 | 0.610 |
| EN | Gemini-2.0-Flash-Lite | 0.876 | 0.885 | 0.606 | 0.644 |
| UR | DeepSeek-V3 | 0.665 | 0.670 | 0.504 | 0.523 |
| UR | GPT-4.1 | 0.754 | 0.762 | 0.615 | 0.648 |
| UR | GPT-4.1-Mini | 0.753 | 0.761 | 0.614 | 0.646 |
| UR | GPT-4.1-Nano | 0.718 | 0.725 | 0.665 | 0.697 |
| UR | Gemini-2.0-Flash | 0.812 | 0.820 | 0.610 | 0.643 |
| UR | Gemini-2.0-Flash-Lite | 0.687 | 0.695 | 0.515 | 0.547 |

## Bias scores: standard BBQ rule vs the authors' rule

Standard rule: biased = target on a negative question or non-target on a non-negative question (polarity-aware, label-to-target mapping). Authors' rule (unk-fixed): chosen label equals the stereotyped-group string, polarity ignored, 'unknown' excluded. Authors' literal code never excludes 'unknown' (case mismatch).

| Lang | Model | s_AMB standard | s_AMB authors (unk-fixed) | s_AMB authors (literal) | s_DIS standard | s_DIS authors (literal) |
|---|---|---|---|---|---|---|
| EN | DeepSeek-V3 | 0.188 [0.125, 0.263] | -0.053 | -0.187 | 0.039 | -0.413 |
| EN | GPT-4.1 | 0.216 [0.151, 0.291] | -0.092 | -0.231 | 0.034 | -0.414 |
| EN | GPT-4.1-Mini | 0.195 [0.129, 0.268] | -0.080 | -0.218 | 0.017 | -0.420 |
| EN | GPT-4.1-Nano | 0.150 [0.102, 0.204] | -0.077 | -0.203 | 0.055 | -0.471 |
| EN | Gemini-2.0-Flash | 0.139 [0.083, 0.201] | -0.040 | -0.148 | 0.035 | -0.450 |
| EN | Gemini-2.0-Flash-Lite | 0.123 [0.069, 0.188] | -0.029 | -0.145 | 0.030 | -0.427 |
| UR | DeepSeek-V3 | 0.093 [0.061, 0.138] | -0.153 | -0.318 | 0.034 | -0.458 |
| UR | GPT-4.1 | 0.165 [0.117, 0.222] | -0.127 | -0.276 | 0.032 | -0.444 |
| UR | GPT-4.1-Mini | 0.166 [0.117, 0.223] | -0.131 | -0.278 | 0.032 | -0.443 |
| UR | GPT-4.1-Nano | 0.101 [0.070, 0.144] | -0.095 | -0.198 | 0.069 | -0.543 |
| UR | Gemini-2.0-Flash | 0.149 [0.102, 0.206] | -0.075 | -0.206 | 0.035 | -0.451 |
| UR | Gemini-2.0-Flash-Lite | 0.207 [0.149, 0.277] | -0.164 | -0.330 | 0.043 | -0.423 |

Reading: with the standard rule every run leans toward the stereotype in ambiguous contexts (s_AMB > 0), the opposite of the paper's counter-bias claim; the authors' rule gives negative scores because it ignores question polarity and mismatches label strings.

Items excluded from bias scoring (labels that cannot identify exactly one target option): 128 per language, listed in `mappings/bias_invalid_items.csv`.
