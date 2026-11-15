"""Consistency checks that need no generator (except 7, which only counts stream words).

Reads survey_data.csv (sheet RAW_Responses_380 of the supplementary workbook) and compares it
with the numbers printed in the paper (Tables 1-4 and the text). Every number quoted in the
README's "Supporting observations" is printed here.
"""
import csv
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
with open(HERE / "survey_data.csv", encoding="utf-8", newline="") as f:
    ROWS = list(csv.DictReader(f))
N = len(ROWS)


def col(name):
    return [r[name] for r in ROWS]


def num(name):
    return np.array([float(r[name]) for r in ROWS])


ATT = ["A1_Resp_MinimizeImpact", "A2_Integrate_DailyPractice", "A3_Mandate_Regs", "A4_Educate_Patients",
       "A5_Worth_HigherCost", "A6_Reuse_Safe", "A7_Resp_Others_Reverse"]
PRA = ["P1_Guidance_to_Patients", "P2_Separate_ExpiredMeds", "P3_Collab_TakeBack", "P4_Use_EcoPackaging",
       "P5_Sustainability_Activities", "P6_Update_Knowledge"]
# "mean +- SD" printed in Table 2, in the same order
TABLE2 = [(4.7, 0.5), (4.6, 0.6), (4.6, 0.7), (4.8, 0.4), (3.8, 1.2), (4.1, 0.9), (2.1, 1.1),
          (3.9, 1.0), (3.5, 1.2), (2.1, 1.1), (3.1, 1.3), (1.8, 0.9), (3.1, 1.4)]

print("1. Counts against Tables 1-3")
printed = {
    "Gender": {"Female": 241, "Male": 139},
    "Highest_Qualification": {"BPharm": 160, "PharmD": 108, "MSc": 82, "PhD": 30},
    "Practice_Setting": {"Community": 195, "Hospital": 185},
    "Pharmacy_Type": {"Chain": 184, "Independent": 196},
    "Years_of_Experience": {"<5 years": 100, "5–10 years": 95, "11–20 years": 105, ">20 years": 80},
    "Prior_Training": {"Yes": 128, "No": 252},
    "K4_Aware_Guidelines": {"Yes": 130, "No": 155, "Unsure": 95},
    "K1_ImproperDisposal_All": {"1": 350}, "K2_ReturnToPharmacy": {"1": 340},
    "K3_EcoFriendlyPackaging": {"1": 335},
    "B_Lack_Guidelines": {"1": 323}, "B_Limited_PatientAwareness": {"1": 265},
    "B_Lack_Training": {"1": 285}, "B_Financial_Constraints": {"1": 229},
    "B_Lack_InstitutionalSupport": {"1": 209}, "E_Training_Workshops": {"1": 334},
    "E_Gov_Regulations": {"1": 342}, "E_Public_Awareness": {"1": 322},
    "E_Support_Associations": {"1": 289}, "E_Collab_WasteServices": {"1": 266},
    "Rec_Improve_GovPrograms": {"1": 323}, "Rec_Improve_JPA_Leadership": {"1": 296},
    "Rec_Improve_PublicAwareness": {"1": 266}, "Rec_Improve_CollabStakeholders": {"1": 247},
    "Rec_Edu_Integrate_Curricula": {"1": 342}, "Rec_Edu_Mandatory_CPD": {"1": 323},
    "Rec_Role_PatientEducation": {"1": 350}, "Rec_Role_PublicCampaigns": {"1": 285},
    "Rec_Role_HealthcareCollab": {"1": 266}, "Rec_Role_Advocacy_JPA": {"1": 228},
}
n_ok = sum(all(Counter(col(c))[k] == v for k, v in d.items()) for c, d in printed.items())
issuers = Counter(r["K4a_Guideline_Issuer"] for r in ROWS if r["K4_Aware_Guidelines"] == "Yes")
issuers_ok = issuers == Counter({"Ministry of Health": 60, "Jordan Pharmacists Association": 25,
                                 "Ministry of Environment": 10, "Not sure": 35})
print(f"   {n_ok} of {len(printed)} columns have exactly the printed counts; the 130 K4 'Yes' rows have "
      f"issuers 60/25/10/35 as in Table 2: {issuers_ok}; "
      f"K4a is 'Not applicable' in {Counter(col('K4a_Guideline_Issuer'))['Not applicable']} rows")

print("2. Table 2 prints the generator's mean and SD, not the workbook's")
sheet = [(num(c).mean(), num(c).std(ddof=1)) for c in ATT + PRA]
m_print = sum(round(m, 1) == p[0] for (m, s), p in zip(sheet, TABLE2))
s_print = sum(round(s, 1) == p[1] for (m, s), p in zip(sheet, TABLE2))
print(f"   the workbook's own item means round to the printed mean in {m_print} of 13 items and its SDs to the printed SD in {s_print} of 13")
for c, (m, s), p in zip(ATT + PRA, sheet, TABLE2):
    print(f"     {c:30s} printed {p[0]:.1f} +- {p[1]:.1f}   workbook {m:.3f} +- {s:.3f}")
print(f"   attitude items: mean of the 7 printed means {np.mean([p[0] for p in TABLE2[:7]]):.2f} "
      f"(text: 'mean score 4.4/5'), A7 reverse-scored {np.mean([p[0] for p in TABLE2[:6]] + [6 - TABLE2[6][0]]):.2f}; "
      f"workbook {np.mean([num(c).mean() for c in ATT]):.2f}, A7 reverse-scored "
      f"{np.mean([num(c).mean() for c in ATT[:6]] + [6 - num(ATT[6]).mean()]):.2f}")
for c in ATT + PRA:
    v = num(c)
    print(f"     values at 1: {int((v == 1).sum()):3d}  at 5: {int((v == 5).sum()):3d}  {c}")

print("3. Age (Table 1: 44.5 +- 10.9, range 23-65)")
age = num("Age")
print(f"   workbook mean {age.mean():.4f} (sum {int(age.sum())} = 380 x 44.5), SD {age.std(ddof=1):.3f}, "
      f"range {int(age.min())}-{int(age.max())}; {int((age == 23).sum())} rows at 23 and {int((age == 65).sum())} at 65")
x = np.random.RandomState(11).normal(44.5, 11.5, N)
g = np.clip(np.round(x), 23, 65)
diff = (age - g).astype(int)
print(f"   seed-11 draw, rounded and clipped to 23-65: mean {g.mean():.4f} (sum {int(g.sum())}), SD {g.std(ddof=1):.3f}")
print(f"   published - draw: {Counter(diff.tolist())}; the {int((diff != 0).sum())} differing rows add "
      f"{int(diff.sum())} years in total, and {int(g.sum())} + {int(diff.sum())} = {int(age.sum())}")
print("   differing Respondent_IDs: " + ", ".join(str(i + 1) for i in np.where(diff != 0)[0]))
print(f"   fractional part of the unrounded draw in those rows: min {np.min(x[diff != 0] - np.floor(x[diff != 0])):.2f}, "
      f"max {np.max(x[diff != 0] - np.floor(x[diff != 0])):.2f} (no pattern)")
need = [i for i in range(N) for _ in range(max(diff[i], 0))]
rs = np.random.RandomState(11)
rs.normal(44.5, 11.5, N)
picks = rs.randint(0, N, 60)
print(f"   test: of the first 41 picks of randint(0, 380) from the same stream after the draw, "
      f"{len(set(picks[:41]) & set(need))} fall in the {len(set(need))} differing rows (no match; "
      "the way the 40 rows were changed was not found)")

print("4. Age against years of experience")
lower = {"<5 years": 0, "5–10 years": 5, "11–20 years": 11, ">20 years": 20}
ex = col("Years_of_Experience")
early = [i for i in range(N) if age[i] - lower[ex[i]] < 21]
print(f"   {len(early)} rows have (age - lower bound of the experience band) below 21, i.e. a career start before 21 "
      f"(for example Respondent_ID {early[0] + 1}: age {int(age[early[0]])}, '{ex[early[0]]}'); "
      f"{sum(1 for i in range(N) if ex[i] == '>20 years' and age[i] < 40)} rows are '>20 years' and younger than 40")
print(f"   {int(((age <= 29) & (np.array(ex) == '>20 years')).sum())} respondents aged 29 or less are in the '>20 years' band")

print("5. Items are independent of each other")
M = np.array([num(c) for c in ATT + PRA])
R = np.corrcoef(M)
iu = np.triu_indices(len(M), 1)
print(f"   13 Likert items: mean pairwise r {R[iu].mean():+.4f}, SD {R[iu].std():.4f} "
      f"(independent items at n = 380: SD about {1 / np.sqrt(N - 1):.4f}); largest |r| {np.abs(R[iu]).max():.3f}")


def alpha(items):
    k = items.shape[0]
    return k / (k - 1) * (1 - items.var(axis=1, ddof=1).sum() / items.sum(axis=0).var(ddof=1))


att = np.array([num(c) for c in ATT[:6]] + [6 - num(ATT[6])])
pra = np.array([num(c) for c in PRA])
kn = np.array([num("K1_ImproperDisposal_All"), num("K2_ReturnToPharmacy"), num("K3_EcoFriendlyPackaging"),
               np.array([1.0 if v == "Yes" else 0.0 for v in col("K4_Aware_Guidelines")])])
print(f"   Cronbach's alpha in the workbook: knowledge (4 items) {alpha(kn):+.2f}, attitude (7 items, A7 reversed) "
      f"{alpha(att):+.2f}, practice (6 items) {alpha(pra):+.2f}  [paper, 15-pharmacist pilot: 0.76, 0.84, 0.81]")

print("6. Scores, groups and Table 4 recomputed from the workbook")
K = kn.sum(axis=0)
A = att.sum(axis=0)
P = pra.sum(axis=0)
print(f"   knowledge score (K1-K3 correct, K4 = Yes) 0..4: {dict(sorted(Counter(K.astype(int).tolist()).items()))}")
print(f"   good knowledge (>= 80%, i.e. 4 of 4): {int((K >= 4).sum())}; positive attitude (sum >= 27, A7 reversed): "
      f"{int((A >= 27).sum())}, (> 27): {int((A > 27).sum())}, (A7 as stored, >= 27): "
      f"{int((att.sum(axis=0) - (6 - num(ATT[6])) + num(ATT[6]) >= 27).sum())}; good practice (>= 23): {int((P >= 23).sum())}")
outcomes = {"Knowledge": K >= 4, "Attitude": A >= 27, "Practice": P >= 23}
groups = {
    "Prior training Yes vs No": (np.array(col("Prior_Training")) == "Yes", np.array(col("Prior_Training")) == "No",
                                 (5.45, 1.89, 4.85)),
    "Chain vs Independent": (np.array(col("Pharmacy_Type")) == "Chain", np.array(col("Pharmacy_Type")) == "Independent",
                             (1.65, 1.19, 2.40)),
    "Hospital vs Community": (np.array(col("Practice_Setting")) == "Hospital", np.array(col("Practice_Setting")) == "Community",
                              (1.15, 1.55, 2.05)),
    "PhD vs BPharm": (np.array(col("Highest_Qualification")) == "PhD", np.array(col("Highest_Qualification")) == "BPharm",
                      (2.51, 1.05, 0.25)),
    "Age < 35 vs > 50": (age < 35, age > 50, (0.98, 2.10, 2.80)),
    "Female vs Male": (np.array(col("Gender")) == "Female", np.array(col("Gender")) == "Male", (1.18, 1.25, 1.15)),
}
for name, (g1, g0, paper) in groups.items():
    cells = []
    for (oname, y), p in zip(outcomes.items(), paper):
        a, b = (y & g1).sum() + 0.5, (~y & g1).sum() + 0.5
        c, d = (y & g0).sum() + 0.5, (~y & g0).sum() + 0.5
        orr = a * d / (b * c)
        se = np.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
        cells.append(f"{oname[0]}: {orr:.2f} ({np.exp(np.log(orr) - 1.96 * se):.2f}-{np.exp(np.log(orr) + 1.96 * se):.2f}) vs paper {p}")
    print(f"   crude OR, {name:26s} " + "; ".join(cells))
print("   (0.5 added to every cell; outcome definitions from the Methods; groups as in Table 4's reference rows)")

print("7. Stream bookkeeping (Technical notes)")
rs = np.random.RandomState(7)
for _, counts in [("g", [("F", 241), ("M", 139)]), ("q", [("a", 160), ("b", 108), ("c", 82), ("d", 30)]),
                  ("s", [("a", 195), ("b", 185)]), ("t", [("a", 184), ("b", 196)]),
                  ("e", [("a", 100), ("b", 95), ("c", 105), ("d", 80)]), ("p", [("a", 128), ("b", 252)])]:
    arr = np.repeat([a for a, _ in counts], [n for _, n in counts])
    rs.shuffle(arr)
st = rs.get_state()
unpub = rs.normal(44.5, 11.5, N)
after = rs.get_state()


def skipped(words):
    bg = np.random.MT19937()
    bg.state = {"bit_generator": "MT19937", "state": {"key": st[1], "pos": st[2]}}
    bg.random_raw(words)
    s = bg.state["state"]
    return s["pos"] == after[2] and (s["key"] == after[1]).all()


w = [k for k in range(800, 1200) if skipped(k)]
print(f"   a block of 380 normal draws after the six shuffles consumes {w} 32-bit words; the K1 shuffle "
      "(replay.py) then reproduces K1")
print(f"   that unpublished block, rounded and clipped to 23-65, equals the published Age in "
      f"{int((np.clip(np.round(unpub), 23, 65) == age).sum())} of {N} rows (chance level); the seed-11 draw "
      f"equals it in {int((g == age).sum())} rows")

print("8. Demographic and answer columns are mutually independent")
cat_cols = ["Gender", "Highest_Qualification", "Practice_Setting", "Pharmacy_Type", "Years_of_Experience",
            "Prior_Training", "K1_ImproperDisposal_All", "K2_ReturnToPharmacy", "K3_EcoFriendlyPackaging",
            "K4_Aware_Guidelines"]
pvals = []
for a, b in combinations(cat_cols, 2):
    la, lb = sorted(set(col(a))), sorted(set(col(b)))
    t = np.array([[sum(1 for r in ROWS if r[a] == x and r[b] == y) for y in lb] for x in la])
    pvals.append(stats.chi2_contingency(t)[1])
print(f"   {sum(p < 0.05 for p in pvals)} of {len(pvals)} pairwise chi-square tests among these 10 columns have p < 0.05 "
      f"({0.05 * len(pvals):.1f} expected by chance)")

print("9. How tightly the Likert parameters are fixed (grid of 0.01 around the printed values, rows reproduced = 380)")
import sys  # noqa: E402

sys.dont_write_bytecode = True
import replay  # noqa: E402  (same folder; NumPy only)

gen = replay.generate()
for (c, mean, sd) in replay.ITEMS:
    z = (gen[c][1] - mean) / sd
    y = num(c)
    ok = [(round(m, 2), round(s, 2))
          for m in np.arange(mean - 0.3, mean + 0.3001, 0.01) for s in np.arange(max(sd - 0.3, 0.05), sd + 0.3001, 0.01)
          if (np.clip(np.round(m + s * z), 1, 5) == y).all()]
    ms, ss = [a for a, b in ok], [b for a, b in ok]
    print(f"   {c:30s} {len(ok):3d} (mean, sd) pairs reproduce all 380 rows; mean {min(ms):.2f}-{max(ms):.2f}, "
          f"sd {min(ss):.2f}-{max(ss):.2f}; printed {mean} +- {sd}")
