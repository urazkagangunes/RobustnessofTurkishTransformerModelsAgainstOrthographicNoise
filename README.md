# Robustness of Turkish Transformer Models Against Orthographic Noise

How should a Turkish sentiment classifier handle spelling errors? We study two decisions for three-way classification (negative, neutral, positive).

1. **How should a fixed training budget be distributed?** We hold the training texts, character positions and number of edits constant. Only the probabilities of the four operations change. On 765 screened reviews, detector-weighted augmentation scored **0.35 macro-F1 points below** uniform augmentation with BERTurk. The paired 95% interval spans zero.
2. **Which decisions does spelling repair change?** On controlled spelling variants, dictionary repair corrected **170** BERTurk errors and turned **155** correct decisions into errors. The net gain of **0.09 percentage points** in accuracy hides both effects.

[Run the public checks](#run-the-public-checks) · [Training design](#training-design) · [External results](#external-results) · [Repair effects](#repair-effects) · [Research workflow](#research-workflow) · [Repository guide](#repository-guide)

## Run the public checks

From the repository root, use Python 3.12. These commands use the standard library and work offline without a GPU, model weights or review text.

~~~sh
python -m unittest revision.test_public -v
python -c "from pathlib import Path; from revision.tables import render; d=Path('docs/aggregates'); out=Path('tmp/public-tables'); out.mkdir(parents=True,exist_ok=True); render(d/'phase5',d/'revision',out)"
~~~

The [tests](revision/test_public.py) check frozen file hashes, sample sizes, reported differences and table generation. The second command writes 18 LaTeX table fragments to `tmp/public-tables/`. The release contains [16 main CSVs](docs/aggregates/phase5/) and [19 follow-up CSVs](docs/aggregates/revision/). Scores in the CSVs use a 0–1 scale. The tables below use a 0–100 scale.

The public files support checking aggregate calculations and formatting the reported estimates. Repeating the paired bootstrap requires group-level counts or predictions. Those records, raw reviews, completed annotation forms and trained checkpoints are outside the public release.

## Training design

Consider `güzel`. We select the `ü` first. Depending on the operation, the result could be `guzel`, `gzel`, `gküzel` or `güüzel`. Choosing the position first keeps a policy that favors ASCII folding from targeting a different set of words.

The [paired generator](robustness/transfer.py) selects eligible texts with probability 0.5 and makes one edit per selected text. B, C and E share the selected texts and positions within each seed. This restricts the comparison to internal positions where all four operations are possible.

| Policy | Implementation | What changes |
|---|---|---|
| A | `clean` | Train on original text. |
| B | `random` | Sample each operation with probability 0.25. |
| C | `empirical` | Weight operations by accepted development candidates with add-one smoothing. |
| E | `noascii` | Remove folding and renormalize C's other weights. |
| D | Dictionary repair | Apply spelling corrections before prediction with A. |
| Guard | `guard` | Filter D's corrections using morphology and polarity before prediction with A. |
| G | Logit interpolation | Combine original and guarded predictions when repair reduces token fragmentation. |

BERTurk, Turkish ELECTRA and TurkishBERTweet each have four training policies and three seeds (42, 43, 44), for **36 fine-tuning runs**. A character SVM provides a separate baseline. D, Guard and G reuse trained models.

### Where the weights come from

| Operation | Detector candidates | Accepted after filtering | Sampling probability in C |
|---|---:|---:|---:|
| ASCII folding | 358 | 291 | 292 / 390 |
| Deletion | 107 | 37 | 38 / 390 |
| Insertion | 177 | 19 | 20 / 390 |
| Repetition | 55 | 39 | 40 / 390 |
| **Total** | **697** | **386** | **1** |

Filtering increases folding's share from 51.4% to 75.4%. Of the 291 accepted folding candidates, 88 restore multiple letters in one word. Training changes only one character at a time. The weights describe what this detector and its filters accept. Estimating the prevalence of errors in unselected reviews would require separate sampling.

[Candidate counts and insertion audit](docs/aggregates/revision/insertions.json) · [Restored characters and seed sensitivity](docs/aggregates/revision/evidence.json)

## External results

BERTurk macro-F1 on raw reviews, averaged over three matched seeds. **C − B** compares detector-weighted and uniform augmentation. Differences use unrounded scores.

| TRSAv1 sample | Reviews | A | B | C | D | Guard | C − B (95% interval) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Primary, spelling screen required | 765 | 73.08 | 71.93 | 71.58 | 73.05 | 73.18 | −0.35 [−1.41, +0.70] |
| Public release, no screen requirement | 2,400 | 75.48 | 75.31 | 75.22 | 75.36 | 75.46 | −0.09 [−0.64, +0.47] |
| Public release, balanced challenge | 720 | 75.15 | 74.81 | 74.77 | 74.60 | 75.04 | −0.04 [−1.04, +0.99] |

**Primary test (H1).** A fixed list of 50 spelling mappings identified eligible reviews in a local derivative of TRSAv1. We sampled 255 per source class. The comparison was inconclusive (unadjusted p = 0.5095). The three seed differences were −1.24, +0.07 and +0.11 points. Omitting seed 42 gives +0.09. The study establishes neither an advantage for C nor equivalence.

**Exploratory follow-up.** The local derivative has no reviews containing commas. The [public release](https://github.com/maydogan23/TRSAv1-Dataset) has 16,333. We excluded earlier groups and used frozen BERTurk checkpoints on two disjoint samples. The first balances source class and comma presence (400 per cell). Only 73 reviews matched the screen. The challenge also balances screen status (60 per cell). Both use rating-derived labels, with no new human annotations.

Intervals use 10,000 paired bootstrap draws, keeping predictions for each sampled group together across policies and seeds. The follow-up resamples within design cells. Intervals quantify sampling uncertainty conditional on the fitted models. Three seeds give limited information about variation across future training runs.

[Primary scores](docs/aggregates/phase5/performance.csv) · [Paired tests](docs/aggregates/phase5/contrasts.csv) · [Class-stratified check](docs/aggregates/revision/stratified.csv) · [Follow-up plan](docs/aggregates/revision/public_plan.json) · [Selection](docs/aggregates/revision/public_selection.json) · [Scores](docs/aggregates/revision/public_scores.csv) · [Differences](docs/aggregates/revision/public_contrasts.csv)

## Repair effects

We created four variants at the same character position for each of 1,447 eligible internal test texts from 818 groups. Each text contributes one original and four variant predictions per seed. The counts below pair the **same BERTurk prediction tasks** before and after dictionary repair (A → D).

| Inputs | Paired decisions | Wrong → correct | Correct → wrong | Net change in accuracy |
|---|---:|---:|---:|---:|
| Originals | 4,341 | 2 | 21 | −0.44 percentage points |
| Four variants | 17,364 | 170 | 155 | +0.09 percentage points |

Guard blocked 19 of the 21 harmful changes on originals and both beneficial changes. Its lower intervention rate is expected from filtering (H3). The transition counts show what that selectivity costs.

**Correct across all five spellings.** Dictionary repair raised BERTurk's joint accuracy from 87.74% to 89.13% (+1.38 percentage points, paired 95% interval [+0.69, +2.13]). Comparing C with B, 94 text–seed pairs gained joint success and 99 lost it (−0.12 points [−0.84, +0.58]). On the 765 raw external reviews, D − A was −0.03 macro-F1 points [−0.98, +0.97]. These exploratory measures answer different questions about consistency and average performance.

[Decision transitions](docs/aggregates/revision/decisions.csv) · [Guard selectivity](docs/aggregates/revision/selectivity.csv) · [Joint accuracy](docs/aggregates/phase5/joint.csv) · [Joint differences](docs/aggregates/revision/joint_pairs.csv) · [Per-operation results](docs/aggregates/revision/matched_operations.csv) · [External comparisons](docs/aggregates/revision/confirm.csv)

## Other evaluations

- **Controlled grid (H2).** On 1,561 internal test texts, four operations at three target rates (5%, 10%, 20%) give 12 conditions. Of 18,732 text–condition rows, 12,996 actually changed. Averaged over the 12 conditions, BERTurk's B − A difference was −0.03 macro-F1 points [−0.45, +0.38]. The [change in the corruption penalty](docs/aggregates/revision/posthoc.csv) and [changed-input results](docs/aggregates/revision/exposure.csv) separate performance on noisy inputs from the loss relative to originals.
- **Human reference.** Two readers independently evaluated 120 randomly drawn pairs and 55 diagnostic pairs from screened reviews. [Strict agreement](docs/aggregates/revision/review_flow.csv) retained 93 and 43 pairs respectively. In the main 93, the [text-based label matched the source label](docs/aggregates/phase5/label_transitions.csv) in 64 cases. Only 7 received a neutral consensus label. See [class-level scores by reference](docs/aggregates/revision/reader_classes.csv) before interpreting macro-F1 on this subset.
- **Prompted systems.** [Nine systems](docs/aggregates/revision/shared.csv) share a comparison on 300 internal groups. Llama 3.1 8B, DeepSeek-R1 8B, BİLGE 9B Base and GPT-OSS 20B ran locally. Jev 1.13 ran remotely via OpenCode. The five systems returned 11,400 valid responses in total. Results apply to these [inference settings](protocol/phase2_inference.json) and this internal sample.

## Research workflow

The following PowerShell examples cover data preparation, model training and analysis in a research workspace. Run them from the repository root. Use separate output directories for new experiments so that previous runs remain available for verification.

### 1. Prepare the grouped FSMTSAD split

Use Python 3.12 and a [PyTorch build](https://pytorch.org/get-started/locally/) compatible with the target hardware. The setup and download steps require network access.

~~~powershell
py -3.12 -m venv .venv-research
$Python = ".\.venv-research\Scripts\python.exe"
& $Python -m pip install -r requirements-transfer.txt
$env:MORPH_PACKAGES = (Resolve-Path .\.venv-research\Lib\site-packages).Path
& $Python -m robustness fetch --output data/upstream
& $Python -m robustness prepare --input data/upstream/fsmtsa.csv --pilot-ids protocol/pilot_ids.json --near-threshold 0.50 --output data/fsmtsad_v2
& $Python -m robustness verify --data data/fsmtsad_v2
~~~

The [pinned FSMTSAD release](https://github.com/kevserbusrazumberoglu/FSMTSAD/tree/1279faaf05fb288734f0f666bce42a48f92c2932) contains 15,853 rows. Grouped v2 retains 12,494 training, 1,561 validation and 1,561 test texts. It keeps detected near-duplicates together and excludes [pilot groups](protocol/pilot_ids.json) from the final test. The [expanded dataset](https://doi.org/10.3390/app15042062) includes generated and transformed examples. Incomplete source-to-derivative identifiers limit what text similarity can verify.

### 2. Prepare the transfer experiment and train models

This step requires two local files. Set `$Source` to their directory. The [lineage record](docs/aggregates/phase5/lineage.json) lists file hashes, row counts and alignment checks.

- `combined_sentiment.csv` is a local derivative of [TSATweets](https://github.com/sercankulcu/sentiment-analysis-of-tweets-in-Turkish/tree/c3c6bf65554fd80f89b1335e9894c9920f9447e2/training%20data), collected by Kulcu and Dogdu (2016) and listed as TSATweets by Najafi and Varol (2024). We used the file to estimate spelling-operation weights and to screen evaluation data for textual overlap. We compared the local rows in order with `negative.txt`, `notr.txt` and `positive.txt` after normalizing labels, Unicode and whitespace. All 6,001 class labels and 5,995 texts matched. The other six local text fields contained spreadsheet error markers. The existing input screen excluded all six.
- `TRSAv1_fixed.csv` contains 133,614 rows. Its complete transformation history from the 150,000-row public release is unavailable. Substituting the public file here changes the sampling frame.

~~~powershell
$Source = "C:\path\to\local-corpora"
$Hf = ".\.venv-research\Scripts\hf.exe"
& $Hf download dbmdz/bert-base-turkish-cased config.json model.safetensors tokenizer_config.json vocab.txt --local-dir data/checkpoints/berturk
& $Hf download dbmdz/electra-base-turkish-cased-discriminator config.json model.safetensors tokenizer_config.json vocab.txt --local-dir data/checkpoints/electra
& $Python -X utf8 -m scripts.fetch_tweet
& $Python -X utf8 -m scripts.prepare_transfer --dev "$Source\combined_sentiment.csv" --external "$Source\TRSAv1_fixed.csv" --morph-packages $env:MORPH_PACKAGES
& $Python -X utf8 -m scripts.char_transfer
& $Python -X utf8 -u -m scripts.run_transfer --gpu 0
& $Python -X utf8 -u -m scripts.run_transfer --gpu 0 --encoders turkishbertweet --seeds 42 43 44 --arms clean random empirical noascii --out results/tweet_v1
~~~

The first training command covers BERTurk and ELECTRA. The second covers TurkishBERTweet. Compare artifacts with the [frozen protocol](protocol/phase2_v1.json) and [file checksums](protocol/phase2_lock.json) before using them in a replication. Fresh model downloads may differ from the archived versions.

### 3. Verify archived runs and rerun the analysis

This stage assumes the original held-out predictions, tokenizer files, independent annotations and shared-system outputs are available locally. [Phase 3](phase3/) verifies supervised evaluation and annotation inputs. [Phase 4](phase4/) covers the shared comparison. [Phase 5](phase5/) computes paired estimates from the archived outputs.

~~~powershell
& $Python -B -X utf8 -m unittest discover -s tests
& $Python -B -X utf8 -m unittest phase3.test_audit phase4.test_phase4 phase5.test_analysis revision.test_public
& $Python -B -X utf8 -m phase3.verify external
& $Python -B -X utf8 -m phase3.verify test
& $Python -B -X utf8 -u -m phase5.run
~~~

### 4. Recompute the exploratory checks

In the original workspace, use the frozen predictions and checkpoints, place the public TRSAv1 CSV at `tmp/TRSAv1-public.csv` and check its SHA-256 against the [sampling plan](docs/aggregates/revision/public_plan.json). Selection requires a fresh panel output directory. These steps reuse the fitted models.

~~~powershell
& $Python -B -X utf8 -m revision.reduce
& $Python -B -X utf8 results/revision/counts/replay.py
& $Python -B -X utf8 -m revision.public_panel "$Source"
& $Python -B -X utf8 -m revision.public_score
& $Python -B -X utf8 -m revision.evidence
& $Python -B -X utf8 -m revision.extra_replay
& $Python -B -X utf8 -m revision.verify_public "$Source"
~~~

[Group reduction](revision/reduce.py) prepares the inputs for [paired replay](revision/replay.py), including B → C joint correctness. The [public sample code](revision/public_panel.py) excludes earlier groups. The [scoring record](docs/aggregates/revision/public_scoring.json) identifies the code and artifacts used for the follow-up.

## Repository guide

| Area | Code and records | Detailed notes in Turkish |
|---|---|---|
| Data, perturbations and training | [Core modules](robustness/) · [Experiment scripts](scripts/) · [Tests](tests/) | [Training design](docs/alti_deney.md) · [Validation checks](docs/yeni_denemeler.md) |
| Protocol and supervised evaluation | [Protocol files](protocol/) · [Verification](phase3/) | [Study plan](docs/ikinci_asama.md) · [Held-out evaluation](docs/ucuncu_asama_kontrol.md) · [Reader study](docs/dis_denetim_v2.md) |
| Prompted systems | [Comparison code](phase4/) · [Settings](protocol/phase2_inference.json) | [Procedure](docs/dorduncu_asama.md) · [Nine-system results](docs/dorduncu_asama_tum.md) |
| Statistical analysis | [Main analysis](phase5/) · [Additional checks](revision/) | [Results](docs/besinci_asama.md) · [All comparisons](docs/besinci_asama_tablolari.md) · [Calculation notes](docs/besinci_asama_kontrol.md) |
| Public results | [Main tables](docs/aggregates/phase5/) · [Follow-up tables](docs/aggregates/revision/) | [Aggregate file guide](docs/aggregates/README.md) |

For historical setup details, see the [earlier pilot and model-specific instructions in Turkish](https://github.com/urazkagangunes/RobustnessofTurkishTransformerModelsAgainstOrthographicNoise/blob/7943da19e6229c176e7ef072e9902f942eb95460/README.md).
