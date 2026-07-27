import os

from langchain.chat_models import init_chat_model

# api_key = os.getenv("CLOSEAI_API_KEY")
# base_url = os.getenv("CLOSEAI_API_BASE")

# api_key = os.getenv("OPENROUTER_API_KEY")
# base_url = os.getenv("OPENROUTER_BASE_URL")

api_key = os.environ.get("OPENAI_API_KEY")
base_url = os.environ.get("OPENAI_API_BASE")

print(f"API Key: {api_key}")
print(f"Base URL: {base_url}")

model = init_chat_model(
    model="gpt-5.5",
    model_provider="openai",
    api_key=api_key,
    base_url=base_url,
)

response = model.invoke("你好！请介绍你自己")
response.pretty_print()