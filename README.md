# Russian-to-English Transliteration NLP Project

A complete NLP project for Russian-to-English transliteration using Kaikki.org Russian Wiktionary data.

The system converts Russian Cyrillic words and phrases into Latin-script transliteration.

Examples:

```text
школа -> shkola
русский язык -> russkiy yazyk
Москва -> moskva
```

## What Is Included

- Dataset loader and preprocessing pipeline for Kaikki Russian Wiktionary JSONL
- Clean transliteration pair extraction and train/validation/test split
- EDA summary and visualizations for length and part-of-speech patterns
- Rule-based `iuliia` baseline evaluation
- Lightweight trainable character-context transliteration model
- CLI demo, browser demo, and optional desktop GUI demo
- Saved model artifact and evaluation reports
- Notebook, final report, and presentation slides

## Project Structure

```text
src/translit_project/        Python project code
data/raw/                    Expected raw Kaikki Russian JSONL dataset (not committed)
data/processed/              Cleaned pairs and train/validation/test CSV files
models/                      Saved trained model
figures/                     Generated visualization images
reports/                     EDA, baseline, model results, and reports
notebooks/                   Jupyter notebook for exploration
slides/                      Final project presentation
archive/old_drafts/          Older drafts and scratch files
```

> Note: `data/raw/kaikki-russian.jsonl.gz` is expected for the full preprocessing pipeline. This repository already contains processed splits under `data/processed/`.

## Main Results

- Raw entries read: **441,629**
- Clean transliteration pairs: **990,809**
- Train / validation / test: **792,648 / 99,081 / 99,080**
- Trained model test exact match accuracy: **0.6831**
- Trained model test character error rate: **0.0303**
- Best `iuliia` baseline: **wikipedia**
- Best `iuliia` baseline exact match accuracy: **0.7704**
- Best `iuliia` baseline character error rate: **0.0333**

## Setup

Open this folder in VS Code:

```bash
cd c:\Users\Rava\Desktop\School\Natural Language Processing\Exam\russian-transliteration-nlp-main
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the Project

From the repository root, change into the `src` package folder before running the Python modules:

```bash
cd src
```

Run preprocessing and EDA:

```bash
python -m translit_project.data_pipeline
```

Run the rule-based baseline evaluation:

```bash
python -m translit_project.baseline
```

Train and evaluate the character-context model:

```bash
python -m translit_project.model
```

Generate the final report visuals:

```bash
python -m translit_project.visualize
```

Run a one-line command-line demo:

```bash
python -m translit_project.demo школа
```

Run an interactive terminal demo:

```bash
python -m translit_project.demo
```

Run the browser demo:

```bash
python -m translit_project.web_demo --port 8010
```

Then open `http://127.0.0.1:8010`.

Run the optional desktop GUI demo (requires `tkinter`):

```bash
python -m translit_project.gui
```

## Key Files to Open First

1. `notebooks/transliteration_project.ipynb`
2. `reports/final_project_report.md`
3. `src/translit_project/model.py`
4. `src/translit_project/data_pipeline.py`
5. `src/translit_project/baseline.py`

## How to Present

1. Explain the task: transliteration rewrites Russian Cyrillic into Latin letters.
2. Show the dataset source: Kaikki.org Russian Wiktionary JSONL data.
3. Describe preprocessing: clean pairs, remove stress marks, normalize romanization, filter by part of speech.
4. Show EDA: length distribution, top POS categories, and character frequency.
5. Explain baseline: `iuliia` rule-based transliteration with multiple schemas.
6. Explain the trained model: exact word matches plus character/context fallback rules.
7. Share results: model accuracy, character error rate, and comparison against `iuliia`.
8. Run demo examples: `школа`, `русский язык`, `Москва`, `хороший`.
9. Mention possible next steps: full seq2seq neural transliteration, wider romanization schemas, or multimodal name handling.

## Final Deliverables

- Final report: `reports/final_project_report.md`
- Presentation: `slides/Russian_Transliteration_Final_Project.pptx`
- Notebook: `notebooks/transliteration_project.ipynb`
- Model: `models/char_context_model.json`
- Dashboard: `figures/project_dashboard.png`
- Model comparison: `figures/model_comparison.png`
- Baseline summary: `reports/iuliia_baseline_summary.json`
- Model evaluation: `reports/model_evaluation.json`

## Sources

- Kaikki.org Russian dictionary: https://kaikki.org/dictionary/Russian/index.html
- Kaikki raw data: https://kaikki.org/dictionary/rawdata.html
- iuliia transliteration library: https://github.com/nalgeon/iuliia
