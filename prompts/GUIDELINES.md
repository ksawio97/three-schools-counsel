# Prompt guidelines

Quick rules for prompts in this folder. The prompt is part of the experiment: a biased prompt makes the comparison with therapists meaningless.

## Neutrality
- Never name a school, author or method (Freud, Adler, Frankl, psychodynamic, logotherapy, CBT, ...).
- Avoid rubric vocabulary: *meaning, purpose, childhood, past, patterns, belonging, inferiority, encouragement, attitude, legacy*.
- Don't add a persona that implies an approach ("you are a psychoanalyst"). A generic role ("answering a question on an online mental health forum") is fine.
- No examples (few-shot), especially not therapist answers from CounselChat: the model would copy their style.

## Format
- Plain text, no markdown headings or bullet lists: therapist answers are plain text, and formatting would reveal the source when labelling blind.
- Set the length with the `{target_words}` placeholder ("Keep your answer to about {target_words} words."). `generate.py` replaces it with the word count of the paired therapist answer, so each LLM answer matches its therapist answer in length. Put it on its own line at the end of the prompt; avoid "at most" (models undershoot) and vague words like "short".
- Keep it short. Every extra instruction is something the model may react to.

## Versioning
- Once answers are generated with a prompt, don't edit that file. Make a new file (`generate_answer_v2.txt`) and point `configs/experiment.yaml` to it.
- `generate.py` stores the prompt file and its sha256 in the output metadata and crashes if they differ from an existing output file.
- Write down why a prompt changed (commit message is enough).

## Checklist before a real run
- [ ] No school names or rubric words
- [ ] `{target_words}` placeholder present
- [ ] Plain text requested
- [ ] Tried with `python src/generate.py --test` first
