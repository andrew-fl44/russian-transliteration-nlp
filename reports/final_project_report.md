# Russian-to-English Transliteration NLP Project

## 1. Project Overview

This project builds a Russian-to-English transliteration system. The input is Russian Cyrillic text and the output is a Latin-script transliteration.

Examples:

- `школа -> shkola`
- `русский язык -> russkiy yazyk`
- `Москва -> moskva`

This is not translation. The meaning stays the same; only the writing system changes.

## 2. Dataset

The project uses a real existing dataset: **Kaikki.org Russian Wiktionary / Wiktextract**. This dataset is useful because it is not only names. It includes Russian words, word forms, phrases, and proper names.

Current processed dataset:

- Raw entries read: **441,629**
- Clean transliteration pairs: **990,809**
- Train pairs: **792,648**
- Validation pairs: **99,081**
- Test pairs: **99,080**

Main part-of-speech groups in the extracted data:

- verb: 571,974
- noun: 253,496
- adj: 132,044
- name: 28,801
- adv: 1,880
- num: 877
- pron: 693
- intj: 442

## 3. Preprocessing

The raw dictionary data was converted into a supervised learning table with Russian input and Latin target columns.

Preprocessing steps:

1. Keep only Russian Cyrillic inputs.
2. Keep only rows with Latin romanization targets.
3. Remove affix-only rows and invalid symbols.
4. Lowercase all text.
5. Remove Russian stress marks.
6. Convert scientific romanization into English-style output:
   - `š -> sh`
   - `ž -> zh`
   - `č -> ch`
   - `x -> kh`
   - `j -> y`
7. Remove duplicate pairs.
8. Add metadata columns: part of speech, source, form tags, input length, and target length.

## 4. EDA Findings

The EDA shows that the dataset is suitable for a character-level transliteration model.

Length summary:

- Russian input length mean: **10.53**
- Russian input median length: **10**
- Latin target length mean: **12.13**
- Latin target median length: **12**

Important conclusion: the dataset is broad and is not limited to names. It includes many verbs, nouns, adjectives, and phrases, which makes the project more useful.

EDA visualizations:

- `figures/length_distribution.png`
- `figures/pos_distribution.png`
- `figures/project_dashboard.png`

## 5. Model Selection

The project includes two model approaches:

### Rule-based baseline

The baseline uses **iuliia**, a Russian transliteration library. It does not learn from data, so it is a good comparison point.

Best iuliia baseline:

- Schema: **wikipedia**
- Exact match accuracy: **0.7704**
- Character error rate: **0.0333**

### Trained model

The implemented model is a **trainable character-context transliteration model**. It learns from the training split and saves a real model artifact in `models/char_context_model.json`.

The model works like this:

1. Learn exact mappings for words seen in the training set.
2. Learn common Latin chunks for Russian characters.
3. Learn context mappings for character neighborhoods.
4. For new words, generate output character by character using learned mappings.

This model is lightweight and easy to run in VS Code. It is also a practical bridge toward a future neural Transformer model.

Trained model result on test sample:

- Training rows used: **120,000**
- Exact entries learned: **119,450**
- Context rules learned: **8,154**
- Test rows evaluated: **20,000**
- Exact match accuracy: **0.6831**
- Character error rate: **0.0303**

## 6. How to Run

Open the project folder in VS Code:

```bash
cd /Users/andrewfilonov/Documents/Codex/NLP/group-project-print-a-doc-contain
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run preprocessing and EDA:

```bash
python -m src.translit_project.data_pipeline
```

Run the iuliia baseline:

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

Run one demo example:

```bash
python -m src.translit_project.demo школа
```

Run interactive demo:

```bash
python -m src.translit_project.demo
```

Open the notebook:

```text
notebooks/transliteration_project.ipynb
```

Open the presentation:

```text
slides/Russian_Transliteration_Final_Project.pptx
```

## 7. How to Present the Project

Use this order in class:

1. **Start with the problem.** Say that transliteration rewrites Russian Cyrillic into Latin letters, and it is used in search, maps, documents, and language tools.
2. **Show the dataset.** Explain that you used Kaikki.org Russian Wiktionary data, not a name-only dataset. Mention the dataset size and the train/validation/test split.
3. **Explain preprocessing.** Show how raw dictionary entries became clean Russian-Latin pairs. Mention stress removal and scientific-to-English romanization conversion.
4. **Show EDA.** Use the length chart and POS chart. The key message is that the dataset is broad and suitable for character-level modeling.
5. **Explain the baseline.** iuliia is rule-based and strong, so it is a fair comparison.
6. **Explain the trained model.** The model learns exact word mappings and character/context mappings from real training data.
7. **Show results.** Compare exact match accuracy and character error rate.
8. **Run the demo.** Use examples such as `школа`, `русский язык`, `Москва`, and `хороший`.
9. **Finish with next steps.** A future improvement is a neural seq2seq Transformer trained on the same cleaned dataset.

## 8. Sources

- Kaikki.org Russian dictionary: https://kaikki.org/dictionary/Russian/index.html
- Kaikki raw data: https://kaikki.org/dictionary/rawdata.html
- iuliia transliteration library: https://github.com/nalgeon/iuliia
