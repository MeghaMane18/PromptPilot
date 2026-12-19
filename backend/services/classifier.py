
import json
from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def classify_task(user_description):

    system_instruction = """
    You are an AI task classifier.

    Identify the category of the user's request.

    Available categories:
    - coding
    - image_generation
    - video_generation
    - writing
    - research
    - data_analysis
    - education
    - business
    - other

    Return ONLY valid JSON in this format:
    {
        "category": "coding",
        "reason": "The user wants to build a Python application"
    }
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": user_description}
        ],
        temperature=0
    )

    result = response.choices[0].message.content

    return json.loads(result)


if __name__ == "__main__":

    test_input = "I want to build an AI chatbot using Python"

    result = classify_task(test_input)

    print("\nClassification Result:\n")
    print(result)
