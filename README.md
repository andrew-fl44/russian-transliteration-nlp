# Russian-to-English Transliteration NLP Project

A complete NLP project for Russian-to-English transliteration using a real existing dataset.

The system converts Russian Cyrillic words and phrases into Latin-script transliteration.

Examples:

```text
школа -> shkola
русский язык -> russkiy yazyk
Москва -> moskva
```

## What Is Included

- Real dataset: Kaikki.org Russian Wiktionary / Wiktextract
- Data loading and preprocessing pipeline
- EDA summary and visualizations
- Rule-based `iuliia` baseline
- Trainable character-context transliteration model
- Saved model artifact
- CLI demo
- Jupyter notebook for VS Code
- Final report and PowerPoint presentation

## Project Structure

```text
src/translit_project/        Python project code
data/raw/                    Raw Kaikki Russian JSONL dataset
data/processed/              Cleaned pairs and train/validation/test CSV files
models/                      Saved trained model
figures/                     EDA and final project visualizations
reports/                     EDA, baseline, model results, final report
notebooks/                   Notebook for VS Code/Jupyter
slides/                      Final PowerPoint presentation
archive/old_drafts/          Old drafts and scratch files kept out of the main view
```

## Main Results

- Raw entries read: **441,629**
- Clean transliteration pairs: **990,809**
- Train / validation / test: **792,648 / 99,081 / 99,080**
- Trained model test exact match accuracy: **0.6831**
- Trained model test character error rate: **0.0303**
- Best `iuliia` baseline: **Wikipedia schema**
- Best `iuliia` baseline exact match accuracy: **0.7704**
- Best `iuliia` baseline character error rate: **0.0333**

## Setup

Open this folder in VS Code:

```bash
cd /Users/andrewfilonov/Documents/Codex/NLP/group-project-print-a-doc-contain
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the Project

Run preprocessing and EDA:

```bash
python -m src.translit_project.data_pipeline
```

Run the rule-based baseline:

```bash
python -m src.translit_project.baseline
```

Train and evaluate the model:

```bash
python -m src.translit_project.model
```

Generate final visualizations:

```bash
python -m src.translit_project.visualize
```

Run a one-line demo:

```bash
python -m src.translit_project.demo школа
```

Run an interactive terminal demo:

```bash
python -m src.translit_project.demo
```

Run the browser demo:

```bash
python -m src.translit_project.web_demo --port 8010
```

Then open `http://127.0.0.1:8010`.

## Open in VS Code

Recommended files to open first:

1. `notebooks/transliteration_project.ipynb`
2. `reports/final_project_report.md`
3. `slides/Russian_Transliteration_Final_Project.pptx`
4. `src/translit_project/model.py`

## How to Present

Use this simple structure:

1. Explain the task: transliteration rewrites Russian Cyrillic into Latin letters.
2. Show the dataset: Kaikki.org Russian Wiktionary data, not only names.
3. Explain preprocessing: clean pairs, remove stress marks, normalize romanization.
4. Show EDA: length distribution and part-of-speech distribution.
5. Explain baseline: `iuliia` is rule-based.
6. Explain trained model: it learns exact mappings and character/context mappings.
7. Show results: accuracy and character error rate.
8. Run demo examples: `школа`, `русский язык`, `Москва`, `хороший`.
9. Mention next improvement: neural seq2seq Transformer on the same cleaned dataset.

## Final Deliverables

- Final report: `reports/final_project_report.md`
- Presentation: `slides/Russian_Transliteration_Final_Project.pptx`
- Notebook: `notebooks/transliteration_project.ipynb`
- Model: `models/char_context_model.json`
- Dashboard: `figures/project_dashboard.png`
- Model comparison: `figures/model_comparison.png`

## Sources

- Kaikki.org Russian dictionary: https://kaikki.org/dictionary/Russian/index.html
- Kaikki raw data: https://kaikki.org/dictionary/rawdata.html
- iuliia transliteration library: https://github.com/nalgeon/iuliia
