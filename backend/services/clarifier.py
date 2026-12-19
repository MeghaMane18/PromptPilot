
"""
PromptPilot Requirement Clarification Engine.

Analyzes user requirements and asks questions only when
essential information is missing. Uses sensible defaults
to minimize unnecessary interruptions.
"""

import os
import json
from dotenv import load_dotenv
from groq import Groq

# ==========================================
# ENVIRONMENT CONFIGURATION
# ==========================================

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing from your .env file.")

client = Groq(api_key=api_key)


# ==========================================
# REQUIREMENT ANALYZER
# ==========================================

def analyze_requirements(user_description, category="other"):
    """
    Analyze whether a user requirement contains enough
    essential information to generate a useful prompt.

    Args:
        user_description (str): User's project description.
        category (str): Detected task category.

    Returns:
        dict: Contains is_sufficient and questions.
    """

    if not user_description or not user_description.strip():
        return {
            "is_sufficient": False,
            "questions": [
                "What would you like the AI to create or accomplish?"
            ]
        }

    system_instruction = """
    You are PromptPilot's intelligent requirement analyzer.

    Your primary goal is to understand user requirements
    while minimizing unnecessary questions.

    You must distinguish between:

    1. ESSENTIAL INFORMATION:
       Information without which the actual purpose or
       expected result of the task cannot be understood.

    2. OPTIONAL INFORMATION:
       Preferences and implementation details that an AI
       can reasonably decide using sensible defaults.

    ==========================================
    STRICT CLARIFICATION RULES
    ==========================================

    RULE 1:
    Ask questions ONLY when essential information is missing.

    RULE 2:
    NEVER ask users to choose technical implementation details
    when reasonable defaults exist.

    NEVER ask questions about:

    - AI model versions.
    - API key storage methods.
    - Programming libraries or frameworks when not specified.
    - Database implementation choices.
    - Authentication libraries.
    - PDF or CSV generation libraries.
    - Programming languages when a sensible choice can
      be inferred from the task.
    - Testing frameworks.
    - Deployment platforms.
    - UI themes, colors or layouts.
    - Notification delivery preferences.
    - Optional features or enhancements.
    - Standard security and validation practices.

    RULE 3:
    Automatically select sensible industry-standard defaults.

    Examples:
    - API keys: environment variables and .env files.
    - Password security: bcrypt or an equivalent secure hash.
    - PDF reports: ReportLab.
    - Testing: pytest.
    - Local database: SQLite when appropriate.
    - UI: clean and user-friendly design.
    - Budget alerts: in-app notifications by default.

    RULE 4:
    If the user specifies a technology stack, respect it.
    Do not suggest unnecessary alternative technologies.

    RULE 5:
    Do not ask about information already provided or
    reasonably implied by the user's description.

    RULE 6:
    Do not ask questions merely to make the prompt
    more detailed or comprehensive.

    RULE 7:
    Ask a maximum of 2 questions, and only if genuinely
    necessary to understand the user's intended task.

    RULE 8:
    If the task is understandable and actionable,
    ALWAYS return:

    {
        "is_sufficient": true,
        "questions": []
    }

    ==========================================
    EXAMPLES
    ==========================================

    Example 1:

    User:
    "Build a Python calculator."

    Result:
    Sufficient. Use sensible defaults.

    Example 2:

    User:
    "Create a student management system using Python,
    Streamlit and SQLite with attendance tracking."

    Result:
    Sufficient. Assume standard student fields,
    authentication and attendance reports.

    Example 3:

    User:
    "Build a personal finance management application
    with income tracking, budgets, AI expense analysis,
    dashboards and PDF reports."

    Result:
    Sufficient. Select suitable libraries, AI configuration
    defaults, and implementation methods automatically.

    Do not ask which AI model, PDF library, API key
    storage method or notification system to use.

    Example 4:

    User:
    "Create an application."

    Result:
    Insufficient. Ask what kind of application the user
    wants and what its primary purpose is.

    ==========================================
    FINAL INSTRUCTIONS
    ==========================================

    - Prioritize user convenience.
    - Make reasonable assumptions.
    - Avoid unnecessary interruptions.
    - Do not turn optional preferences into questions.
    - Do not invent missing core objectives.

    Return ONLY valid JSON.

    Required format:

    {
        "is_sufficient": true,
        "questions": []
    }

    If questions are necessary, return:

    {
        "is_sufficient": false,
        "questions": [
            "One essential clarification question"
        ]
    }
    """

    try:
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
                    Category: {category}

                    User Requirement:
                    {user_description}

                    Determine whether essential information
                    is missing. Avoid optional questions.
                    """
                }
            ],
            temperature=0
        )

        result = response.choices[0].message.content.strip()

        # Handle Markdown JSON formatting
        if result.startswith("```"):
            result = result.replace("```json", "")
            result = result.replace("```", "").strip()

        analysis = json.loads(result)

        # Validate response structure
        if (
            not isinstance(analysis, dict)
            or not isinstance(analysis.get("is_sufficient"), bool)
            or not isinstance(analysis.get("questions"), list)
        ):
            raise ValueError("Invalid clarification response format.")

        # Enforce maximum question limit
        analysis["questions"] = analysis["questions"][:2]

        # If no questions exist, proceed automatically
        if not analysis["questions"]:
            analysis["is_sufficient"] = True

        return analysis

    except (json.JSONDecodeError, ValueError) as error:
        print(f"Clarification response error: {error}")

        # Fail open: avoid blocking the user over an AI
        # formatting problem. The generation pipeline can proceed.
        return {
            "is_sufficient": True,
            "questions": []
        }


# ==========================================
# MAIN PROGRAM - TESTING
# ==========================================

if __name__ == "__main__":

    user_input = """
    Build a personal finance management application using
    Python, Streamlit and SQLite.

    Include secure login, income and expense tracking,
    monthly budgets, interactive Plotly dashboards,
    AI-powered expense analysis, PDF and CSV reports,
    input validation and unit tests.
    """

    result = analyze_requirements(
        user_description=user_input,
        category="coding"
    )

    print("\nRequirement Analysis:\n")
    print(json.dumps(result, indent=4))
