# Reproducing data in "Assessing Knowledge, Attitudes, and Practices (KAP) related to green pharmacy among community and hospital pharmacists in Jordan" with a random number generator

**Summary**
- 17,060 of 17,100 cells in the supplementary sheet `RAW_Responses_380` (380 respondents, 45 data columns)
  are reproduced by NumPy's seeded generator: 44 columns completely, and 340 of the 380 `Age` rows.
- The recipe is three seeds. Seed 7 gives the demographic, knowledge and barrier/enabler columns (shuffles of
  arrays built from the **Table 1-3 counts**) and the 13 Likert items (`clip(round(normal(mean, sd)))`
  with the **Table 2 "mean ± SD"** as parameters). Seed 13 gives the ten `Rec_` columns. Seed 11 gives `Age`.
- The paper presents the sheet as the answers of 380 surveyed pharmacists and does not say that values were
  simulated. The workbook's own `Codebook` sheet describes `Age` as "simulated within 23–65".
- Recomputed from the sheet, Table 2's SDs, the reported Cronbach's alphas and the Table 4 odds ratios do
  not hold (observations 2, 4, 6).

## Paper

Abdel-Qader D. H., Al-Kubaisi K. A., Al Mazrouei N., Ibrahim R., Alhusban A. "Assessing Knowledge,
Attitudes, and Practices (KAP) related to green pharmacy among community and hospital pharmacists in
Jordan." *BMC Medical Education* 2026; 26: 476, published 2 March 2026.
[doi:10.1186/s12909-026-08600-5](https://doi.org/10.1186/s12909-026-08600-5) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC13019981).

## Dataset

The supplementary file `12909_2026_8600_MOESM2_ESM.xlsx` has two sheets: `RAW_Responses_380` (380 rows, 46
columns; `survey_data.csv`) and `Codebook` (`codebook.csv`). The columns are `Respondent_ID`, `Age`, six
demographic columns, knowledge items `K1`-`K4` and `K4a`, 13 Likert items (`A1`-`A7`, `P1`-`P6`), ten
barrier/enabler flags and ten recommendation flags.

What the paper says about these data:
- Methods: "This cross-sectional survey was conducted over a one-month period among 380 licensed pharmacists
  practicing in community and hospital settings across Jordan’s three administrative regions."
- Data availability: "Data are available in the supplementary material."
- The only statement about random numbers concerns the choice of pharmacies: "A computer-generated random
  number sequence was used to select participants from lists within each stratum, ensuring the sample was
  representative of the national distribution of pharmacies."

What the workbook's `Codebook` sheet says (the supplementary file, not the article): `Age` is "Years
(integer); simulated within 23–65"; the demographic and knowledge columns have "exact" counts (for example
"exact counts: 241/139"); the Likert items are "approx mean 4.7" and so on.

## Finding

```python
rs = np.random.RandomState(7)
for col in [Gender, Highest_Qualification, Practice_Setting, Pharmacy_Type, Years_of_Experience, Prior_Training]:
    a = np.repeat(labels, counts); rs.shuffle(a)               # counts as printed in Table 1
rs.normal(44.5, 11.5, 380)                                      # 380 draws, not published
for col in [K1, K2, K3, K4, K4a]: shuffle (Table 2 counts)      # K4a: 130 labels into the K4 = "Yes" rows
for item in [A1..A7, P1..P6]:
    x = rs.normal(TABLE2_MEAN, TABLE2_SD, 380); published = np.clip(np.round(x), 1, 5)
for col in [B_ x5, E_ x5]: shuffle(np.array([1]*n + [0]*(380-n)))    # Table 3 counts

rs = np.random.RandomState(13)
for col in Rec_ x10: shuffle(np.array([1]*n + [0]*(380-n)))          # Table 3 counts
Age = np.clip(np.round(np.random.RandomState(11).normal(44.5, 11.5, 380)), 23, 65)
```

- **Counts.** Every shuffled column holds exactly the counts printed in Tables 1-3 (for example 241 Female and
  139 Male). Only the order of the rows is drawn.
- **Likert items: 4,940 of 4,940 cells.** Each item is one block of 380 normal draws, the blocks follow each
  other in column order, and the mean and SD are the item's printed "mean ± SD" in Table 2 (for example
  `A5_Worth_HigherCost`: 3.8 and 1.2). Draws are rounded and clipped to 1-5.
- **Age: 340 of 380 rows.** Draws from seed 11 (mean 44.5, SD 11.5, the Table 1 mean), rounded and
  clipped to 23-65. The other 40 rows are above the draw (see "Not explained").
- The paper does not say that any response value was simulated.

`python replay.py` regenerates every cell, writes `compare.csv` and exits non-zero unless every claimed cell is
reproduced. It prints:

    shuffled columns ...: 11780 of 11780 cells reproduced
    Likert items ...: 4940 of 4940 cells reproduced
    Age ...: 340 of 340 claimed cells reproduced; the other 40 rows are listed, not claimed ...

    17060 of 17060 claimed cells reproduced (Respondent_ID, the row number, is not drawn).

## Published vs generated values

First rows, one `Age` row that is not reproduced (ID 8) and the last rows of seven of the 45 columns; `compare.csv` has all of them. For `Age` and the Likert items "generated" is the draw rounded as
printed (and clipped), and "draw" is the exact generator output.

<table>
<tr><th rowspan="2">ID</th><th colspan="3">Age</th><th colspan="2">Gender</th><th colspan="2">K1_ImproperDisposal_All</th><th colspan="3">A1_Resp_MinimizeImpact</th><th colspan="3">A5_Worth_HigherCost</th><th colspan="3">P6_Update_Knowledge</th><th colspan="2">B_Lack_Guidelines</th></tr>
<tr><th>published</th><th>generated</th><th>draw</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>draw</th><th>published</th><th>generated</th><th>draw</th><th>published</th><th>generated</th><th>draw</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>65</td><td>65</td><td>64.619</td><td>Female</td><td>Female</td><td>1</td><td>1</td><td>5</td><td>5</td><td>4.584</td><td>2</td><td>2</td><td>2.020</td><td>5</td><td>5</td><td>7.083</td><td>1</td><td>1</td></tr>
<tr><td>2</td><td>41</td><td>41</td><td>41.210</td><td>Male</td><td>Male</td><td>1</td><td>1</td><td>3</td><td>3</td><td>3.484</td><td>2</td><td>2</td><td>1.698</td><td>4</td><td>4</td><td>4.151</td><td>1</td><td>1</td></tr>
<tr><td>3</td><td>39</td><td>39</td><td>38.928</td><td>Male</td><td>Male</td><td>1</td><td>1</td><td>5</td><td>5</td><td>5.232</td><td>5</td><td>5</td><td>5.361</td><td>2</td><td>2</td><td>1.767</td><td>1</td><td>1</td></tr>
<tr><td>8</td><td>49</td><td>48</td><td>48.127</td><td>Male</td><td>Male</td><td>1</td><td>1</td><td>5</td><td>5</td><td>5.246</td><td>4</td><td>4</td><td>4.306</td><td>2</td><td>2</td><td>2.064</td><td>1</td><td>1</td></tr>
<tr><td colspan="19">…</td></tr>
<tr><td>379</td><td>47</td><td>47</td><td>46.537</td><td>Female</td><td>Female</td><td>1</td><td>1</td><td>4</td><td>4</td><td>4.382</td><td>2</td><td>2</td><td>2.247</td><td>4</td><td>4</td><td>4.119</td><td>1</td><td>1</td></tr>
<tr><td>380</td><td>50</td><td>50</td><td>50.280</td><td>Female</td><td>Female</td><td>1</td><td>1</td><td>4</td><td>4</td><td>4.382</td><td>3</td><td>3</td><td>2.714</td><td>5</td><td>5</td><td>5.106</td><td>1</td><td>1</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Tables 1-3 are the generator's input.** 30 of 30 checked columns have exactly the printed counts, and the
   130 "Yes" rows of `K4` carry the issuers 60/25/10/35 of Table 2.
2. **Table 2 prints the generator's parameters.** The printed "mean ± SD" of all 13 items are the parameters
   that reproduce the sheet. The sheet's own item means round to the printed mean in 8 of 13 items and its SDs
   to the printed SD in only 2 of 13 (for example `A5`: printed 3.8 ± 1.2, sheet 3.73 ± 1.07; `A7`: 2.1 ± 1.1
   against 2.09 ± 0.96).
3. **Age (Table 1: 44.5 ± 10.9, 23-65).** The sheet has mean 44.5000 (sum 16,910 = 380 × 44.5), SD 10.93. The
   seed-11 draw, rounded and clipped, has sum 16,869. The 40 differing rows add exactly 41 years (39 rows
   by 1, one by 2), which gives the printed mean.
4. **Cronbach's alpha.** The sheet gives +0.07 (knowledge, 4 items), +0.03 (attitude, A7 reverse-scored) and +0.04
   (practice). The paper reports 0.76, 0.84 and 0.81 from a pilot of 15 pharmacists, so these are not the same
   data; the sheet's items are as unrelated as independent columns: the 78 pairwise correlations among the
   13 items have mean -0.001 and SD 0.054 (0.051 expected at n = 380).
5. **Independent demographics.** 2 of 45 pairwise chi-square tests among ten categorical columns have
   p < 0.05 (2.2 expected by chance). 7 respondents aged 29 or less are in the "> 20 years" experience band.
6. **Table 4 and the text.** With the Methods' cut-offs, the sheet has 96 respondents with good knowledge, 364
   (score ≥ 27, A7 reverse-scored) or 344 (> 27) with positive attitude and 14 with good practice. The crude odds
   ratios recomputed from the sheet differ from Table 4: prior training gives 0.81 / 0.63 / 1.14 for knowledge /
   attitude / practice against 5.45 / 1.89 / 4.85; chain against independent pharmacy 1.09 / 0.32 / 1.41 against
   1.65 / 1.19 / 2.40. The text's "mean score 4.4/5" for attitudes is 4.36 from the printed item means and 4.30
   from the sheet (A7 reverse-scored).

## Not explained

- **The 40 `Age` rows** (Respondent_IDs listed by `checks.py`, observation 3). Each is 1 year above the
  seed-11 draw, one is 2 years above. The extra years sum to the amount that gives the printed mean of 44.5. How
  those rows were chosen was not found: random picks from the same stream (`checks.py`) do not hit them.
- **The 380 unpublished draws on seed 7**, between `Prior_Training` and `K1`. They are not any published column.
  Rounded and clipped, they equal `Age` in 10 of 380 rows (chance level).
- **`Respondent_ID`** is the row number 1 to 380 and takes no draws.
- **Table 4.** Its odds ratios do not follow from the sheet (observation 6). They may come from other data or
  different outcome definitions; the repository cannot say which.
- **How the values entered the paper.** A reproduced match does not show it. Possible neutral explanations
  include a placeholder or demonstration file uploaded in place of the survey data.

## Open checks

- Whether the authors hold a different (collected) dataset. No earlier version was searched for.
- The article's contributions statement names "M.A.S.", and the five listed authors have no such initials.
- Whether the knowledge score uses more items than the four columns in the sheet, which would change observation 6.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-14).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values
  entered the paper.

## Technical notes

- **Stream bookkeeping.** `np.random.RandomState(seed)` is the legacy Mersenne Twister. After the six demographic
  shuffles, a block of 380 normal draws consumes 940 32-bit words (`checks.py`, 7), and the `K1` shuffle then
  reproduces `K1`; the 13 Likert blocks follow `K4a` directly, 380 draws apart.
- **The screen's description.** The screen found `Age` as five fragments of seed 11 (the 40 shifted rows
  interrupt it) and seven Likert columns on seed 7 (positions 4170-7210). Its kit fits a separate affine map
  to each and reproduces 2,597 of 2,729 values; the recipe above reproduces all of those columns.
- **Likert parameters** (`checks.py`, 9). On a 0.01 grid the printed mean ± SD is the only pair that reproduces
  `A5`, `A6`, `A7`, `P1`, `P3` and `P4`; `A4` accepts 51 pairs (mean 4.59-4.93).

## Related reproductions

- [Al Mazrouei N., Al-Kubaisi K. A., Abdel-Qader D. H., Abduelkarem A. R., Alzoubi K. H., Shara M. A.,
  Mottershead R. "Digital health literacy as a predictor of patient safety culture: evidence from a
  multi-centre study of Jordanian nurses." *J Pharm Policy Pract* 2026](https://github.com/Metascience-Observatory-Reproductions/J-Pharm-Policy-Pract-2026-PMC13072690-10.1080--20523211.2026.2650578-nurse-survey-data).
  Shared authors: Al-Kubaisi, Abdel-Qader, Al Mazrouei (ORCID iDs match). The same kind of recipe.
- [Al Kubaisi K., Abdel-Qader D. H., Al Mazrouei N., et al. "Assessing community pharmacists’ responses to
  pregnancy-related nausea and vomiting: A national simulated patient study in Jordan." *PLOS One*
  2025](https://github.com/Metascience-Observatory-Reproductions/PLOS-One-2025-PMC12725735-10.1371--journal.pone.0339327-pharmacist-nausea-vomiting-consult-times).
  Shared authors: Al-Kubaisi (ORCID match), Abdel-Qader and Al Mazrouei (same affiliations). A consultation-time
  column is reproduced by a seeded normal draw.
- [Al Mazrouei N., et al. "Evaluating liver type fatty acid binding protein as a diagnostic and prognostic
  biomarker in metabolic dysfunction-associated steatotic liver disease in pediatric patients." *PLOS One*
  2025](https://github.com/Metascience-Observatory-Reproductions/PLOS-One-2025-PMC12483236-10.1371--journal.pone.0333581-fasting-blood-sugar).
  Shared author: Al Mazrouei (University of Sharjah affiliation only). A fasting-blood-sugar column is
  reproduced by a seeded normal draw.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a
well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
authors probably used that language), so you do not need to trust any detection tool: run
them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 12909_2026_8600_MOESM2_ESM.xlsx [RAW_Responses_380], column 'Age' | `np.random.seed(11)`, then `np.random.normal(44.61070690300651, 11.497434004582994, 164)` | — | 88–163 | 57 of 71 |
| F1B2 | 12909_2026_8600_MOESM2_ESM.xlsx [RAW_Responses_380], column 'Age' | `np.random.seed(11)`, then `np.random.normal(44.5, 11.5, 332)` | — | 278–331 | 51 of 51 |
| F1B3 | 12909_2026_8600_MOESM2_ESM.xlsx [RAW_Responses_380], column 'Age' | `np.random.seed(11)`, then `np.random.normal(44.53, 11.52, 87)` | — | 61–86 | 24 of 24 |
| F1B4 | 12909_2026_8600_MOESM2_ESM.xlsx [RAW_Responses_380], column 'Age' | `np.random.seed(11)`, then `np.random.normal(44.61349506700021, 11.531213924276114, 357)` | — | 333–356 | 18 of 24 |
| F1B5 | 12909_2026_8600_MOESM2_ESM.xlsx [RAW_Responses_380], column 'Age' | `np.random.seed(11)`, then `np.random.normal(44.54, 11.58, 233)` | — | 207–232 | 23 of 23 |
| F2B1 | 12909_2026_8600_MOESM2_ESM.xlsx [RAW_Responses_380], column 'A6_Reuse_Safe' | `np.random.seed(7)`, then `np.random.randint(0, 2**16)`, then `np.random.normal(4.0781932133290795, 0.8173756728505376, 4929)` | — | 4550–4928 | 347 of 366 |
| F2B2 | 12909_2026_8600_MOESM2_ESM.xlsx [RAW_Responses_380], column 'P4_Use_EcoPackaging' | `np.random.seed(7)`, then `np.random.randint(0, 2**16)`, then `np.random.normal(3.086423809599021, 1.213003501218779, 6830)` | — | 6450–6829 | 355 of 370 |
| F2B3 | 12909_2026_8600_MOESM2_ESM.xlsx [RAW_Responses_380], column 'A7_Resp_Others_Reverse' | `np.random.seed(7)`, then `np.random.randint(0, 2**16)`, then `np.random.normal(2.120668555362558, 1.0398491906696876, 5310)` | — | 4930–5309 | 343 of 363 |
| F2B4 | 12909_2026_8600_MOESM2_ESM.xlsx [RAW_Responses_380], column 'P2_Separate_ExpiredMeds' | `np.random.seed(7)`, then `np.random.randint(0, 2**16)`, then `np.random.normal(3.482153090007176, 1.1562874522228757, 6070)` | — | 5690–6069 | 349 of 362 |
| F2B5 | 12909_2026_8600_MOESM2_ESM.xlsx [RAW_Responses_380], column 'A5_Worth_HigherCost' | `np.random.seed(7)`, then `np.random.randint(0, 2**16)`, then `np.random.normal(3.775289495394988, 1.118288248896442, 4550)` | — | 4170–4549 | 335 of 358 |
| F2B6 | 12909_2026_8600_MOESM2_ESM.xlsx [RAW_Responses_380], column 'P3_Collab_TakeBack' | `np.random.seed(7)`, then `np.random.randint(0, 2**16)`, then `np.random.normal(2.137906534484887, 1.0124721770462854, 6450)` | — | 6070–6449 | 343 of 359 |
| F2B7 | 12909_2026_8600_MOESM2_ESM.xlsx [RAW_Responses_380], column 'P6_Update_Knowledge' | `np.random.seed(7)`, then `np.random.randint(0, 2**16)`, then `np.random.normal(3.101746480052896, 1.3593578721084996, 7590)` | — | 7210–7589 | 352 of 358 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `survey_data.csv` | sheet `RAW_Responses_380` of the supplementary workbook, transcribed |
| `codebook.csv` | sheet `Codebook`, transcribed |
| `replay.py` | regenerates every cell with NumPy; writes `compare.csv`; exits non-zero on any mismatch |
| `checks.py` | the supporting observations (needs NumPy and SciPy) |
| `compare.csv` | published, generated and diff for every column |
| `requirements.txt` | `numpy`, `scipy` |
| `sources/` | the downloaded workbook; not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This research received no specific grant from any funding agency, commercial or not-for-profit."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
