"""LLM providers. Each is one class with generate(system_prompt, user_message) -> dict with the keys
modelVersion, answerText, refused, finishReason, blockReason. Register it in BACKENDS by model name prefix."""
from google import genai
from google.genai import types


class GeminiBackend:
    def __init__(self, model: str, temperature: float):
        self.model = model
        self.temperature = temperature
        self.client = genai.Client()  # reads GEMINI_API_KEY

    def generate(self, system_prompt: str, user_message: str) -> dict:
        config = types.GenerateContentConfig(system_instruction=system_prompt, temperature=self.temperature)
        response = self.client.models.generate_content(model=self.model, contents=user_message, config=config)
        # blocked or empty answers are marked as refused
        candidate = response.candidates[0] if response.candidates else None
        finish = candidate.finish_reason.value if candidate and candidate.finish_reason else None
        feedback = response.prompt_feedback
        block = feedback.block_reason.value if feedback and feedback.block_reason else None
        text = response.text
        return {
            "modelVersion": response.model_version,  # exact version the API served
            "answerText": text,
            "refused": block is not None or not text or finish not in ("STOP", "MAX_TOKENS"),
            "finishReason": finish,
            "blockReason": block,
        }


# model name prefix -> implementation;
BACKENDS = {"gemini-": GeminiBackend}


def get_backend(model: str, temperature: float):
    backend = next((cls for prefix, cls in BACKENDS.items() if model.startswith(prefix)), None)
    if backend is None:
        raise ValueError(f"No backend for model '{model}'. Known prefixes: {list(BACKENDS)}")
    return backend(model, temperature)
