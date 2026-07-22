# Presentation Talk Track

Use this as a simple script for introducing the project.

## Slide 1: Title

Hello, our project is Russian-to-English transliteration. The goal is to convert Russian Cyrillic words into Latin letters. This is not translation; the word keeps the same meaning, but it is written in another alphabet.

## Slide 2: Project Goal and Dataset

We selected a real existing dataset from Kaikki.org, which is extracted from Russian Wiktionary using Wiktextract. This dataset is useful because it is not only names. It contains verbs, nouns, adjectives, phrases, and proper names. After preprocessing, we extracted 990,809 clean transliteration pairs.

## Slide 3: Pipeline

Our pipeline has several steps. First, we load the raw dictionary data. Then we extract Russian words and their Latin romanization. After that, we clean the pairs, split the data into train, validation, and test sets, run EDA, train the model, compare it with the iuliia baseline, and finally run a demo.

## Slide 4: Preprocessing

Preprocessing is important because raw Wiktionary data is rich but noisy. We kept only Cyrillic Russian inputs and Latin targets, removed invalid rows and duplicates, lowercased the data, removed stress marks, and converted scientific romanization into a more English-style transliteration. For example, š becomes sh, ž becomes zh, and č becomes ch.

## Slide 5: EDA - Word Lengths

This chart shows the distribution of Russian input lengths and Latin target lengths. Most words are short or medium length, which is good for character-level modeling. The median Russian input length is 10 characters, and the median Latin target length is 12 characters.

## Slide 6: EDA - Part of Speech

This chart shows that the dataset is not only names. The largest categories are verbs, nouns, and adjectives. This makes the project more useful because the model learns transliteration patterns from many types of Russian words.

## Slide 7: Model Implementation

The trained model is a character-context transliteration model. It learns from the training set. It stores exact mappings for words it has seen, and for unseen words it uses learned character and context mappings. The model was trained on 120,000 real training rows and saved as a JSON model artifact.

## Slide 8: Baseline vs Trained Model

We used iuliia as a rule-based baseline. It is strong because Russian transliteration has many clear rules. The best iuliia schema was Wikipedia. Our trained model reached 68.31% exact match accuracy and 0.0303 character error rate on the test sample. This means many mistakes are small, often only one character.

## Slide 9: Demo and Launch

The project can be launched from VS Code. We can run preprocessing, baseline, training, visualization, and demo from the terminal. For the live demo, I can enter words like школа, русский язык, Москва, or хороший and show the predicted Latin transliteration.

## Slide 10: Sources and Final Files

The main sources are Kaikki.org Russian dictionary data and the iuliia transliteration library. The final project includes code, data, reports, figures, a notebook, a trained model, a demo, and a PowerPoint presentation.

## Short Final Summary

In summary, we completed a full NLP pipeline: real data, preprocessing, EDA, baseline, trained model, evaluation, visualizations, and demo. A future improvement would be to train a neural sequence-to-sequence Transformer on the same cleaned dataset.
