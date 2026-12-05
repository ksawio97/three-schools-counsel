# Schools vs. Models

**Which psychotherapy school do LLMs speak when answering people with depression?** This project compares how often therapists and large language models use elements of the three Viennese schools of psychotherapy (Freud, Adler, Frankl) when answering depression-related questions.

> Status: work in progress (pilot study)

## Research question

When answering the same depression-related questions, do therapists or LLMs use more elements of psychodynamic therapy (Freud), individual psychology (Adler) and logotherapy (Frankl)?

The project describes the *language* of the answers. It does not judge which answer is better or more effective.

**Why depression only?** Limiting the study to one topic keeps topic from confounding the comparison (different problems may naturally invite different schools), and all three schools have something to say about depression.

## Data

- [CounselChat](https://huggingface.co/datasets/nbertagnolli/counsel-chat): questions from users and answers written by therapists, filtered to questions with the topic `depression`. The dataset revision is pinned in `src/download.py`.
- LLM answers generated for the same questions (see `prompts/`).

## Method

1. Select questions with the topic `depression` and take the top-voted therapist answer for each.
2. Generate an LLM answer for each question with a neutral prompt, asking for about the same length as a typical therapist answer.
3. Hand-label ~50 answers (25 therapist, 25 LLM; blind to source) using the rubric in `configs/rubric.yaml`.
4. Validate an LLM judge against the hand labels (Cohen's kappa).
5. Label all answers with the LLM judge.
6. Compare the presence of each school between therapists and the LLM.
7. Positive control: check that the rubric detects answers deliberately written "as an Adlerian / logotherapist / psychoanalyst".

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
configs/    rubric and experiment settings (incl. topic filter)
prompts/    prompts for generation and judging
src/        pipeline: download → sample → generate → judge → agreement → analyze
notebooks/  exploration and final plots
results/    figures and tables
```

## How to run

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # add your API key

python src/download.py   # saves raw data to data/raw/ (never edited)
python src/sample.py     # filters to depression questions
python src/generate.py
python src/judge.py
python src/agreement.py
python src/analyze.py
```

## Results

_Coming soon._

## Limitations

- Conclusions hold only for depression-related questions, not for other topics.
- Upvotes in CounselChat are low (the top depression answer has 9), so many questions tie at the cut-off for the 25 used questions (e.g. 18 questions with 2 upvotes). Ties are broken by a pseudo-random key computed from `seed` (in `configs/experiment.yaml`) and the question ID, so the order of a question does not change when other questions are added or removed. Roughly a third of the sample is effectively a random pick among equally voted questions rather than "the most upvoted".
- One human annotator, without clinical training.
- Short forum answers are not full therapy.
- Results depend on the specific model, prompt and date.
- CounselChat may be part of the models' training data.
- The rubric applies human categories to models (an anthropocentric approach).

## Ethics

The questions describe personal difficulties. This repo does not quote long passages or name therapists. Examples are paraphrased. Data is downloaded by script and not committed.

## Author

Ksawery Kuczyński · [GitHub](https://github.com/ksawio97)