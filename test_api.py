import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

try:
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "user",
                "content": "Hello, introduce yourself as a customer support assistant."
            }
        ],
        max_tokens=150
    )

    print("AI RESPONSE:")
    print(response.choices[0].message.content)

except Exception as e:
    print("Error:", e)