"""Regenerate the survey workbook published with Abdel-Qader et al. (2026) with NumPy's seeded generator.

`survey_data.csv` is the sheet RAW_Responses_380 of the supplementary workbook
12909_2026_8600_MOESM2_ESM.xlsx (380 rows, 46 columns). The recipe has three parts.

Stream A, np.random.RandomState(7), drawn in this order:
    6 columns   np.random.shuffle of an array that holds the Table 1 counts
                Gender, Highest_Qualification, Practice_Setting, Pharmacy_Type,
                Years_of_Experience, Prior_Training
    380 normal draws, not published (the stream is consumed as if Age had been drawn here)
    K1, K2, K3  shuffle of 1s and 0s (Table 2 counts), K4 shuffle of Yes/No/Unsure,
    K4a         shuffle of the 130 issuer labels, placed in the rows where K4 is "Yes"
    13 items    np.clip(np.round(np.random.normal(mean, sd, 380)), 1, 5), with the Table 2
                "mean +- SD" printed in the paper as (mean, sd)
    10 columns  B_ and E_ shuffles of 1s and 0s (Table 3 counts)
Stream B, np.random.RandomState(13): the ten Rec_ columns, shuffles of 1s and 0s (Table 3 counts).
Stream C, np.random.RandomState(11): Age = np.clip(np.round(normal(44.5, 11.5, 380)), 23, 65).
    340 of 380 rows are reproduced; the other 40 rows are 1 year higher (one is 2 years higher)
    and are NOT claimed (see README, "Not explained").

The script writes compare.csv (published, generated, diff for every column) and exits non-zero
unless every claimed cell is reproduced. Respondent_ID is the row number and is not drawn.
For the 13 Likert items and for Age, `generated` is the exact draw before rounding and clipping;
for the other columns it is the value the shuffle puts in that row (labels have no diff).
Needs only NumPy.
"""
import csv
import sys
from collections import OrderedDict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 380

# (column, [(label, count), ...]) -- the counts are those printed in Tables 1-3 of the paper
DEMOGRAPHICS = [
    ("Gender", [("Female", 241), ("Male", 139)]),
    ("Highest_Qualification", [("BPharm", 160), ("PharmD", 108), ("MSc", 82), ("PhD", 30)]),
    ("Practice_Setting", [("Community", 195), ("Hospital", 185)]),
    ("Pharmacy_Type", [("Chain", 184), ("Independent", 196)]),
    ("Years_of_Experience", [("<5 years", 100), ("5–10 years", 95), ("11–20 years", 105), (">20 years", 80)]),
    ("Prior_Training", [("Yes", 128), ("No", 252)]),
]
KNOWLEDGE = [
    ("K1_ImproperDisposal_All", [(1, 350), (0, 30)]),
    ("K2_ReturnToPharmacy", [(1, 340), (0, 40)]),
    ("K3_EcoFriendlyPackaging", [(1, 335), (0, 45)]),
    ("K4_Aware_Guidelines", [("Yes", 130), ("No", 155), ("Unsure", 95)]),
]
ISSUERS = [("Ministry of Health", 60), ("Jordan Pharmacists Association", 25),
           ("Ministry of Environment", 10), ("Not sure", 35)]
# (column, mean, sd): the "mean +- SD" of the item in Table 2 (attitude items, then practice items)
ITEMS = [
    ("A1_Resp_MinimizeImpact", 4.7, 0.5),
    ("A2_Integrate_DailyPractice", 4.6, 0.6),
    ("A3_Mandate_Regs", 4.6, 0.7),
    ("A4_Educate_Patients", 4.8, 0.4),
    ("A5_Worth_HigherCost", 3.8, 1.2),
    ("A6_Reuse_Safe", 4.1, 0.9),
    ("A7_Resp_Others_Reverse", 2.1, 1.1),
    ("P1_Guidance_to_Patients", 3.9, 1.0),
    ("P2_Separate_ExpiredMeds", 3.5, 1.2),
    ("P3_Collab_TakeBack", 2.1, 1.1),
    ("P4_Use_EcoPackaging", 3.1, 1.3),
    ("P5_Sustainability_Activities", 1.8, 0.9),
    ("P6_Update_Knowledge", 3.1, 1.4),
]
# selected = 1 counts, Table 3 (barriers, enablers)
BARRIERS_ENABLERS = [
    ("B_Lack_Guidelines", 323), ("B_Limited_PatientAwareness", 265), ("B_Lack_Training", 285),
    ("B_Financial_Constraints", 229), ("B_Lack_InstitutionalSupport", 209),
    ("E_Training_Workshops", 334), ("E_Gov_Regulations", 342), ("E_Public_Awareness", 322),
    ("E_Support_Associations", 289), ("E_Collab_WasteServices", 266),
]
# Table 3, recommendations
RECOMMENDATIONS = [
    ("Rec_Improve_GovPrograms", 323), ("Rec_Improve_JPA_Leadership", 296),
    ("Rec_Improve_PublicAwareness", 266), ("Rec_Improve_CollabStakeholders", 247),
    ("Rec_Edu_Integrate_Curricula", 342), ("Rec_Edu_Mandatory_CPD", 323),
    ("Rec_Role_PatientEducation", 350), ("Rec_Role_PublicCampaigns", 285),
    ("Rec_Role_HealthcareCollab", 266), ("Rec_Role_Advocacy_JPA", 228),
]
AGE_MEAN, AGE_SD, AGE_LO, AGE_HI = 44.5, 11.5, 23, 65
# Respondent_IDs whose published Age is above the seed-11 draw (not claimed; README "Not explained")
AGE_NOT_CLAIMED = [8, 11, 13, 25, 27, 28, 35, 36, 38, 39, 40, 41, 46, 48, 61, 68, 88, 114, 118, 146, 148, 165, 172, 180, 185, 194, 207, 229, 234, 248, 249, 255, 258, 276, 278, 333, 348, 358, 362, 365]


def shuffled(rs, counts):
    arr = np.repeat([lab for lab, _ in counts], [n for _, n in counts])
    rs.shuffle(arr)
    return arr


def binary(rs, n_selected):
    arr = np.array([1] * n_selected + [0] * (N - n_selected))
    rs.shuffle(arr)
    return arr


def generate():
    """Return {column: ("label"|"item"|"age", values)}; values are labels, or exact draws."""
    out = OrderedDict()
    # Stream A
    rs = np.random.RandomState(7)
    for col, counts in DEMOGRAPHICS:
        out[col] = ("label", shuffled(rs, counts))
    rs.normal(AGE_MEAN, AGE_SD, N)          # 380 draws between Prior_Training and K1; not published
    for col, counts in KNOWLEDGE[:3]:
        out[col] = ("label", shuffled(rs, counts))
    out[KNOWLEDGE[3][0]] = ("label", shuffled(rs, KNOWLEDGE[3][1]))
    issuers = shuffled(rs, ISSUERS)
    yes = out["K4_Aware_Guidelines"][1] == "Yes"
    k4a = np.full(N, "Not applicable", dtype=object)
    k4a[yes] = issuers
    out["K4a_Guideline_Issuer"] = ("label", k4a)
    for col, mean, sd in ITEMS:
        out[col] = ("item", rs.normal(mean, sd, N))
    for col, n_sel in BARRIERS_ENABLERS:
        out[col] = ("label", binary(rs, n_sel))
    # Stream B
    rs = np.random.RandomState(13)
    for col, n_sel in RECOMMENDATIONS:
        out[col] = ("label", binary(rs, n_sel))
    # Stream C
    out["Age"] = ("age", np.random.RandomState(11).normal(AGE_MEAN, AGE_SD, N))
    return out


def main():
    with open(HERE / "survey_data.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == N
    gen = generate()
    columns = list(rows[0])
    assert columns[0] == "Respondent_ID" and sorted(columns[1:]) == sorted(gen), "column set differs"

    header = ["Respondent_ID"]
    for c in columns[1:]:
        header += [f"{c}_published", f"{c}_generated", f"{c}_diff"]
    out = [[r["Respondent_ID"]] for r in rows]
    ok = {c: 0 for c in columns[1:]}
    for c in columns[1:]:
        kind, vals = gen[c]
        for i, r in enumerate(rows):
            pub = r[c]
            if kind == "label":
                g = vals[i]
                is_num = isinstance(g, (int, np.integer))
                if is_num:
                    d = float(pub) - float(g)
                    out[i] += [pub, str(int(g)), "0" if d == 0 else f"{d:.2e}"]
                else:
                    out[i] += [pub, str(g), ""]
                ok[c] += str(g) == pub
            else:
                lo, hi = (AGE_LO, AGE_HI) if kind == "age" else (1, 5)
                g = float(vals[i])
                d = float(pub) - g
                out[i] += [pub, repr(g), "0" if d == 0 else f"{d:.2e}"]
                ok[c] += float(pub) == min(max(float(np.round(g)), lo), hi)
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(out)

    groups = [
        ("shuffled columns (Table 1-3 counts; Stream A and B)", [c for c in columns[1:]
                                                                if gen[c][0] == "label"]),
        ("Likert items (clip(round(normal(Table 2 mean, sd))), 1-5)", [c for c, _, _ in ITEMS]),
    ]
    claimed = total = 0
    for name, cols in groups:
        k = sum(ok[c] for c in cols)
        claimed += k
        total += N * len(cols)
        print(f"{name}: {k} of {N * len(cols)} cells reproduced")
    # Age: claimed rows are all rows except AGE_NOT_CLAIMED
    age_rows = [i for i, r in enumerate(rows) if int(r["Respondent_ID"]) not in AGE_NOT_CLAIMED]
    kind, vals = gen["Age"]
    age_ok = sum(float(rows[i]["Age"]) == min(max(float(np.round(vals[i])), AGE_LO), AGE_HI) for i in age_rows)
    age_unclaimed_ok = sum(float(rows[i]["Age"]) == min(max(float(np.round(vals[i])), AGE_LO), AGE_HI)
                           for i in range(N) if i not in age_rows)
    claimed += age_ok
    total += len(age_rows)
    print(f"Age (clip(round(normal(44.5, 11.5, 380)), 23, 65), seed 11): {age_ok} of {len(age_rows)} claimed cells "
          f"reproduced; the other {N - len(age_rows)} rows are listed, not claimed ({age_unclaimed_ok} of them equal the draw)")
    print()
    print(f"{claimed} of {total} claimed cells reproduced (Respondent_ID, the row number, is not drawn).")
    return 0 if claimed == total and age_unclaimed_ok == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
