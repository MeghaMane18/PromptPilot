
import os
import json
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def evaluate_prompt(generated_prompt):

    system_instruction = """
    You are PromptPilot's expert prompt evaluator.

    Evaluate the quality of the given prompt using these
    five criteria:

    1. Clarity
    2. Specificity
    3. Completeness
    4. Structure
    5. Effectiveness

    Give each criterion a score between 0 and 20.

    Calculate the total score out of 100.

    Provide:
    - Individual scores
    - Overall score
    - Strengths
    - Weaknesses
    - Suggestions for improvement

    Return ONLY valid JSON in this format:

    {
        "scores": {
            "clarity": 18,
            "specificity": 17,
            "completeness": 16,
            "structure": 19,
            "effectiveness": 18
        },
        "overall_score": 88,
        "strengths": [
            "Clear instructions"
        ],
        "weaknesses": [
            "Missing examples"
        ],
        "suggestions": [
            "Add practical examples"
        ]
    }
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": system_instruction
            },
            {
                "role": "user",
                "content": f"""
                Evaluate this generated prompt:

                {generated_prompt}
                """
            }
        ],
        temperature=0
    )

    result = response.choices[0].message.content

    return json.loads(result)


# Test the evaluator
if __name__ == "__main__":

    test_prompt = """
    You are an expert Python developer.

    Create a student management system using Python.

    Include student registration, attendance tracking,
    marks management and report generation.

    Provide clean, well-commented code.
    """

    evaluation = evaluate_prompt(test_prompt)

    print("\nPrompt Evaluation:\n")
    print(json.dumps(evaluation, indent=4))
