import pandas as pd

from utils.data import get_dataset_df, get_questions_df, get_worked_on_question_ids, load_config

# from dotenv import load_dotenv
# from google import genai
# load_dotenv()                 # reads GEMINI_API_KEY from .env
# client = genai.Client()


def choose_questions(df: pd.DataFrame, topic: str) -> pd.DataFrame:
    """Questions to generate LLM answers for: the same ones that have a therapist answer (paired design)."""
    ids = get_worked_on_question_ids(topic)
    questions_df = get_questions_df(df, topic).set_index("questionID")
    # same order as the therapist answers file
    return questions_df.loc[ids].reset_index()


if __name__ == "__main__":
    cfg = load_config()
    questions = choose_questions(get_dataset_df(), cfg["data"]["topic"])
    print(len(questions), questions["questionID"].tolist())
