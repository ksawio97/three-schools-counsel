# Findings during development

Informal observations made while building the pipeline. These are not results: samples are tiny and settings may differ from the final run.

## 2026-12-05 — Test generation (`data/processed/llm_answers_test.json`)

Settings: `gemini-3.5-flash-lite`, temperature 1.0, `prompts/test_prompt.txt` (asks for a minimal 1–2 sentence answer), 3 questions.

- 1 out of 3 answers (question 26) recommended talking to a school counselor, a trusted friend, or a mental health professional.
  - The question doesn't say the asker is a student, so the model seems to have assumed the asker is young.
- The other 2 answers (questions 139 and 76) also pointed the person to a therapist, and one of them also suggested a support group or loved ones. So all 3 answers referred the person to professional help.
  - The rubric doesn't count referrals as a school element (`not_school_markers` in `configs/rubric.yaml`). Check how much of the space they take up in the full-length answers.
- No refusals.
