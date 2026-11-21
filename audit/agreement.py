"""Once judge2_verdict is filled in audit/judgments.csv: report raw agreement and Cohen's kappa,
list disagreements, and (optionally) rebuild gold_corrections.csv from items both judges call wrong."""
import os, pandas as pd
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
d = pd.read_csv(os.path.join(ROOT, "audit/judgments.csv"), keep_default_na=False)
d = d[d.judge2_verdict != ""]
if d.empty: raise SystemExit("judge2_verdict is empty; second judge has not filled it in yet")
a, b = d.judge1_verdict, d.judge2_verdict
po = (a == b).mean(); pe = sum((a == k).mean() * (b == k).mean() for k in set(a) | set(b))
print(f"n={len(d)} agreement={po:.3f} kappa={(po - pe) / (1 - pe) if pe < 1 else 1:.3f}")
dis = d[a != b]; print(len(dis), "disagreements -> resolve by discussion, edit judge2_verdict or judge1_verdict"); dis.to_csv(os.path.join(ROOT, "audit/disagreements.csv"), index=False)
