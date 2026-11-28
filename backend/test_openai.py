import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv(dotenv_path=".env")

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    print("API Key not found! Check your .env file.")
else:
    print("API Key loaded successfully!")

    client = OpenAI(api_key=api_key)

    response = client.responses.create(
        model="gpt-5.5",
        input="Hello! I am building an AI Business Intelligence project."
    )

    print(response.output_text)