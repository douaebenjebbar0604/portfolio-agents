import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()

MODEL = os.getenv("MODEL", "groq:openai/gpt-oss-120b")


def get_llm():
    """Return the chat model shared by all agents."""
    return init_chat_model(MODEL, temperature=0, max_retries=6)