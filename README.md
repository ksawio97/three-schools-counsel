# Schools vs. Models

**Which psychotherapy school do LLMs speak?** This project compares how often therapists and large language models use elements of the three Viennese schools of psychotherapy (Freud, Adler, Frankl) when answering the same help-seeking questions.

## Research question

Do therapists or LLMs use more elements of psychoanalysis (Freud), individual psychology (Adler) and logotherapy (Frankl)?

The project describes the *language* of the answers. It does not judge which answer is better or more effective.

## Data

- [CounselChat](https://huggingface.co/datasets/nbertagnolli/counsel-chat): questions from users and answers written by therapists.
- LLM answers generated for the same questions (see `prompts/`).

## Method

...

## Rubric (short version)

Each school is taken from one published source; every code points to the exact item or section it comes from.

| School | Source | Codes |
|---|---|---|
| Freud (psychodynamic) | Comparative Psychotherapy Process Scale, PI subscale ([Hilsenroth et al., 2005](https://doi.org/10.1037/0033-3204.42.3.340); [scoring manual](https://supp.apa.org/psycarticles/supplemental/0033-3204.42.3.340/pst_hilsenroth0110_web_supplement.pdf)) | 4 |
| Adler | StatPearls: *Adlerian Therapy* ([PubMed](https://pubmed.ncbi.nlm.nih.gov/38261699/)) | 4 |
| Frankl | Meaning-Centered Psychotherapy ([Breitbart, 2015](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/FC4F6E5A2AE335EA5F960BA296E877C3/S1478951515001133a.pdf/creating-your-soul-in-every-moment-meaning-creativity-and-attitude.pdf); [Breitbart et al., 2012, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC3646315/table/T1)) | 4 |

Related items from each source are grouped into 4 broad codes per school, to keep hand-labelling manageable and the schools comparable.

Each answer gets 0/1 for every code; an answer with no school elements is a valid result. Only the Freud codes come from a validated rating instrument; Adler and Frankl codes come from a clinical reference and a therapy manual. See `configs/rubric.yaml` for definitions and references.

## Project structure

```
configs/    rubric and experiment settings
prompts/    prompts for generation and judging
src/        pipeline: sample → generate → judge → agreement → analyze
notebooks/  exploration and final plots
results/    figures and tables
```

## How to run

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # add your API key

python src/sample.py
python src/generate.py
python src/judge.py
python src/agreement.py
python src/analyze.py
```

## Results

_Coming soon._

## Limitations

- One human annotator, without clinical training.
- Short forum answers are not full therapy.
- Results depend on the specific model, prompt and date.
- CounselChat may be part of the models' training data.
- The rubric applies human categories to models (an anthropocentric approach).

## Ethics

The questions describe personal difficulties. This repo does not quote long passages or name therapists. Examples are paraphrased. Data is downloaded by script and not committed.

## Author

Ksawery Kuczyński · [GitHub](https://github.com/ksawio97)