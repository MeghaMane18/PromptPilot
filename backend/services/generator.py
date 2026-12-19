
import os
from dotenv import load_dotenv
from groq import Groq, RateLimitError, AuthenticationError, APIConnectionError, APIStatusError

from backend.services.classifier import classify_task


# =========================================================
# CONFIGURATION
# =========================================================

load_dotenv()

MODEL_NAME = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

MAX_INPUT_LENGTH = 12000

MODE_TOKEN_LIMITS = {
    "Smart Optimization": 1600,
    "Detailed Prompt": 2600,
    "Creative Prompt": 1800
}


# =========================================================
# PROMPT MODES
# =========================================================

PROMPT_MODES = {
    "Smart Optimization": """
Create a clear, practical, well-structured prompt.

Rules:
- Preserve the user's original objective and requirements.
- Improve clarity, organization, and precision.
- Do not add features the user did not request.
- Do not introduce unnecessary technologies or dependencies.
- Use sensible defaults for minor missing details.
- Keep the solution appropriate for the project's complexity.
- Make the prompt implementation-ready without making it unnecessarily long.
""",

    "Detailed Prompt": """
Create a comprehensive, implementation-ready prompt.

Include relevant sections such as:
1. Role and project objective.
2. Project overview.
3. Core functional requirements.
4. Technical requirements and technology stack.
5. Application structure and architecture.
6. Data storage and processing requirements.
7. Error handling and security.
8. Expected deliverables.
9. Setup and execution instructions.
10. Testing requirements.

Rules:
- Include only sections relevant to the user's project.
- Preserve every explicitly requested feature.
- Do not invent additional mandatory features.
- Do not assume an AI provider, database, framework, or API
  unless the user specifies it or it is genuinely necessary.
- Explain reasonable assumptions where details are missing.
- Keep optional enhancements in a separate optional section.
- Avoid unnecessarily complicated architecture.
- Do not promise unrealistic performance or security guarantees.
""",

    "Creative Prompt": """
Create an innovative and engaging prompt while keeping it practical.

Rules:
- Preserve the original project objective and technology choices.
- Improve the user experience and overall solution quality.
- Suggest creative improvements only when they genuinely
  support the requested objective.
- Do not turn optional ideas into mandatory requirements.
- Do not introduce unrelated features, APIs, or services.
- Keep the implementation achievable and technically realistic.
- Separate optional enhancements from core requirements.
"""
}


# =========================================================
# GLOBAL PROMPT ENGINEERING RULES
# =========================================================

GLOBAL_INSTRUCTIONS = """
You are PromptPilot, an expert AI prompt engineer.

Your responsibility is to transform a user's rough project
description into one high-quality, complete, optimized prompt.

IMPORTANT RULES:

1. REQUIREMENT PRESERVATION
Preserve the user's original objective, features, constraints,
and explicitly selected technologies.

2. NO UNREQUESTED FEATURES
Never invent major features, modules, user roles, integrations,
or requirements that the user did not request.

3. TECHNOLOGY CONTROL
Use the technology stack specified by the user.
If no stack is specified, recommend a simple and appropriate
stack only when necessary.
Do not add libraries merely because they are popular.

4. AI PROVIDER NEUTRALITY
Do not assume that the user's application must use OpenAI,
Gemini, Anthropic, Groq, or another specific AI provider.
Only select a provider when the user explicitly requests it.
The selected target AI tool is where the generated prompt
will be used. It is NOT automatically the application's
AI service provider.

5. MISSING INFORMATION
Use sensible defaults for minor missing details.
Do not ask unnecessary questions.
Do not invent important business requirements.
Clearly state important assumptions when needed.

6. SECURITY AND TECHNICAL ACCURACY
Give realistic security instructions.
Never describe Python exec(), restricted __builtins__,
threading.Timer, or a simple subprocess timeout as a
production-grade security sandbox.
If arbitrary code execution is required, specify proper
OS-level or container isolation, resource limits, and
network restrictions.
If secure isolation cannot be provided, require execution
to be disabled or clearly marked as demonstration-only.

7. DATABASE AND DEPENDENCIES
Prefer built-in functionality when sufficient.
For example, use Python's sqlite3 module when SQLite is
requested instead of adding an unnecessary ORM.
Do not add fallback technologies without a real need.

8. OPTIONAL ENHANCEMENTS
Keep optional features in a separate section.
Never make optional enhancements mandatory.

9. IMPLEMENTATION QUALITY
Ask for maintainable, readable, modular code.
Include appropriate error handling and input validation.
Do not overengineer simple projects.

10. HONEST OUTPUT
Do not request fake metrics, fabricated test results,
or unsupported claims.
Specify how important metrics should be calculated
from actual data.

11. DELIVERABLES
Include only relevant deliverables, such as source code,
project structure, requirements, documentation, setup
instructions, and tests.

12. FINAL QUALITY CHECK
Before returning the prompt, verify:
- The original objective is unchanged.
- All requested features are covered.
- The selected technologies are preserved.
- No unnecessary features have been introduced.
- Security instructions are technically realistic.
- The final prompt is clear and ready to use.

OUTPUT RULE:
Return only the final optimized prompt.
Do not provide an explanation of your improvements,
an evaluation score, or multiple alternative prompts.
"""


# =========================================================
# CATEGORY DETECTION
# =========================================================

def detect_category(user_description):
    """Detect the project category using the existing classifier."""

    try:
        result = classify_task(user_description)

        if isinstance(result, dict):
            return result.get("category", "other")

        if isinstance(result, str):
            return result

        return "other"

    except Exception:
        return "other"


# =========================================================
# PROMPT GENERATION
# =========================================================

def generate_prompt(
    user_description,
    category="other",
    target_tool="ChatGPT",
    mode="Smart Optimization"
):
    """
    Generate one optimized prompt using Groq.

    Args:
        user_description: Original project description.
        category: Project category.
        target_tool: AI tool where the generated prompt
                     will be used.
        mode: Smart Optimization, Detailed Prompt,
              or Creative Prompt.

    Returns:
        A complete optimized prompt as a string.
    """

    # Validate user input
    if not isinstance(user_description, str):
        raise ValueError("Project description must be text.")

    user_description = user_description.strip()

    if not user_description:
        raise ValueError("Please enter a project description.")

    if len(user_description) > MAX_INPUT_LENGTH:
        raise ValueError(
            f"Description is too long. Maximum allowed length "
            f"is {MAX_INPUT_LENGTH} characters."
        )

    # Validate selected mode
    if mode not in PROMPT_MODES:
        raise ValueError(
            "Invalid mode. Choose Smart Optimization, "
            "Detailed Prompt, or Creative Prompt."
        )

    # Validate target tool
    if not isinstance(target_tool, str) or not target_tool.strip():
        target_tool = "ChatGPT"

    target_tool = target_tool.strip()

    # Automatically detect category when not provided
    if not category or category == "other":
        category = detect_category(user_description)

    # Get API key
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is missing. Please configure it "
            "in your .env file."
        )

    # Initialize Groq client
    client = Groq(api_key=api_key)

    # Build system instruction
    system_instruction = f"""
{GLOBAL_INSTRUCTIONS}

SELECTED PROMPT MODE:
{mode}

MODE-SPECIFIC INSTRUCTIONS:
{PROMPT_MODES[mode]}

PROJECT CATEGORY:
{category}

TARGET AI TOOL:
{target_tool}

Remember:
The target AI tool is the destination for this prompt.
Do not assume it is the AI provider used inside the
application being described.
"""

    user_message = f"""
Transform the following project description into
one complete, optimized prompt.

ORIGINAL USER DESCRIPTION:
{user_description}

Return only the final prompt.
"""

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": system_instruction
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ],
            max_completion_tokens=MODE_TOKEN_LIMITS[mode]
        )

        generated_prompt = response.choices[0].message.content

        if not generated_prompt or not generated_prompt.strip():
            raise RuntimeError(
                "The AI returned an empty response. Please try again."
            )

        return generated_prompt.strip()

    except RateLimitError:
        raise RuntimeError(
            "Groq rate limit reached. Please wait before trying again. "
            "If the issue continues, reduce the prompt size or output "
            "token limit."
        )

    except AuthenticationError:
        raise RuntimeError(
            "Groq authentication failed. Check your GROQ_API_KEY."
        )

    except APIConnectionError:
        raise RuntimeError(
            "Unable to connect to Groq. Check your internet connection."
        )

    except APIStatusError as error:
        raise RuntimeError(
            f"Groq API error: {error.status_code}. "
            "Please try again later."
        )

    except Exception as error:
        raise RuntimeError(
            f"Prompt generation failed: {str(error)}"
        )


# =========================================================
# COMMAND LINE TESTING
# =========================================================

if __name__ == "__main__":

    print("\n======================================")
    print("       PROMPTPILOT GENERATOR")
    print("======================================\n")

    print("Enter your project description:")
    user_description = input("> ").strip()

    if not user_description:
        print("\nPlease enter a valid description.")
        raise SystemExit(1)

    print("\nSelect your target AI tool:")
    print("1. ChatGPT")
    print("2. Claude")
    print("3. Gemini")
    print("4. Midjourney")

    tool_choice = input("\nEnter choice (1-4): ").strip()

    tools = {
        "1": "ChatGPT",
        "2": "Claude",
        "3": "Gemini",
        "4": "Midjourney"
    }

    target_tool = tools.get(tool_choice, "ChatGPT")

    print("\nSelect prompt generation mode:")
    print("1. Smart Optimization")
    print("2. Detailed Prompt")
    print("3. Creative Prompt")

    mode_choice = input("\nEnter choice (1-3): ").strip()

    modes = {
        "1": "Smart Optimization",
        "2": "Detailed Prompt",
        "3": "Creative Prompt"
    }

    mode = modes.get(mode_choice)

    if not mode:
        print("\nInvalid mode selected.")
        raise SystemExit(1)

    try:
        print("\nGenerating your optimized prompt...\n")

        result = generate_prompt(
            user_description=user_description,
            target_tool=target_tool,
            mode=mode
        )

        print("\n======================================")
        print("       GENERATED OPTIMIZED PROMPT")
        print("======================================\n")

        print(result)

        print("\n======================================")
        print("Generation completed successfully.")
        print("======================================\n")

    except Exception as error:
        print(f"\nError: {error}")
