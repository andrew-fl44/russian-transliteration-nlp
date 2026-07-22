# Launch Guide

## Open Project

```bash
cd /Users/andrewfilonov/Documents/Codex/NLP/group-project-print-a-doc-contain
code .
```

If `code .` is not available, open VS Code and choose **File -> Open Folder**.

## Install Dependencies

```bash
python -m pip install -r requirements.txt
```

## Fast Demo

```bash
python -m src.translit_project.demo школа
python -m src.translit_project.demo "русский язык"
```

## Interactive Terminal Demo

```bash
python -m src.translit_project.demo
```

Type Russian words and use `exit` to stop.

## Browser Demo

```bash
python -m src.translit_project.web_demo --port 8010
```

Open:

```text
http://127.0.0.1:8010
```

## Reproduce the Project

```bash
python -m src.translit_project.data_pipeline
python -m src.translit_project.baseline
python -m src.translit_project.model
python -m src.translit_project.visualize
python scripts/build_final_presentation.py
```

## Presentation Files

- PowerPoint: `slides/Russian_Transliteration_Final_Project.pptx`
- Talk track: `reports/presentation_talk_track.md`
- Final report: `reports/final_project_report.md`
- Notebook: `notebooks/transliteration_project.ipynb`
