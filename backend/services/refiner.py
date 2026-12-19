
import os
import json
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def refine_prompt(original_prompt, evaluation):

    system_instruction = """
    You are PromptPilot's expert Prompt Refinement Engine.

    Your job is to improve an existing AI prompt using
    the evaluation feedback provided.

    Follow these rules:

    1. Preserve the original user's objective.
    2. Fix the weaknesses identified by the evaluator.
    3. Apply the improvement suggestions.
    4. Improve clarity, specificity and completeness.
    5. Add missing details where appropriate.
    6. Organize the prompt into clear sections.
    7. Do not change the original objective.
    8. Do not answer the original request.

    Return ONLY valid JSON in this format:

    {
        "refined_prompt": "The complete improved prompt",
        "improvements": [
            "Description of improvement 1",
            "Description of improvement 2"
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
                Original Prompt:
                {original_prompt}

                Evaluation Feedback:
                {json.dumps(evaluation, indent=4)}

                Improve the original prompt using this feedback.
                """
            }
        ],
        temperature=0.3
    )

    result = response.choices[0].message.content

    return json.loads(result)


if __name__ == "__main__":

    test_prompt = """
    Create a student management system using Python.

    Include student registration, attendance tracking,
    marks management and report generation.

    Provide clean, well-commented code.
    """

    test_evaluation = {
        "overall_score": 73,
        "weaknesses": [
            "Missing database details",
            "No interface type specified",
            "Missing testing requirements"
        ],
        "suggestions": [
            "Use SQLite for data storage",
            "Specify a command-line interface",
            "Include basic unit tests"
        ]
    }

    result = refine_prompt(test_prompt, test_evaluation)

    print("\nRefined Prompt:\n")
    print(result["refined_prompt"])

    print("\nImprovements Made:\n")
    print(json.dumps(result["improvements"], indent=4))
