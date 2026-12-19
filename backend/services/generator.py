
import os
from dotenv import load_dotenv
from groq import Groq

from backend.services.classifier import classify_task


# ==========================================
# ENVIRONMENT CONFIGURATION
# ==========================================

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing from your .env file.")

client = Groq(api_key=api_key)

MODEL_NAME = "openai/gpt-oss-120b"


# ==========================================
# PROMPT GENERATION MODES
# ==========================================

PROMPT_MODES = {

    "Smart Optimization": """
    Create a practical, balanced and effective AI prompt.

    Focus on:
    - Understanding the user's actual objective.
    - Preserving all important requirements.
    - Organizing instructions into logical sections.
    - Providing sufficient context and actionable details.
    - Using sensible defaults for unspecified details.
    - Keeping the prompt concise and easy to execute.

    IMPORTANT:
    - Do not expand the project scope unnecessarily.
    - Do not introduce technologies without a valid reason.
    - Do not add optional features as mandatory requirements.
    - Correct obvious technical mistakes in the instructions.
    - Avoid repetitive explanations.

    The result should be complete but not unnecessarily lengthy.
    """,

    "Detailed Prompt": """
    Create a comprehensive, professional and implementation-ready
    AI prompt with sufficient technical detail.

    Include relevant sections such as:

    1. Role and expertise.
    2. Objective and background context.
    3. Functional requirements.
    4. Technical requirements.
    5. Project architecture and module responsibilities.
    6. Implementation instructions.
    7. Input validation and error handling.
    8. Security considerations.
    9. Edge cases and assumptions.
    10. Testing requirements.
    11. Expected deliverables.
    12. Quality standards and success criteria.

    For software development tasks:
    - Explain the responsibilities of important modules.
    - Include practical implementation requirements.
    - Specify how components should work together.
    - Include appropriate testing and documentation.
    - Organize large implementations into logical phases.

    IMPORTANT:
    - Preserve the user's specified technology stack.
    - Do not introduce unrelated frameworks or dependencies.
    - Do not make every possible feature mandatory.
    - Avoid unnecessarily complicated architecture.
    - Ensure the requirements are technically feasible.
    - Do not invent exact dependency versions unless requested.
    - Prefer precise instructions over excessive explanations.

    The final prompt should be detailed, consistent and actionable.
    """,

    "Creative Prompt": """
    Create an imaginative, innovative and engaging AI prompt.

    Encourage the target AI to explore original ideas and
    meaningful improvements related to the user's objective.

    Focus on:

    1. INNOVATION:
       Explore fresh concepts and alternative approaches.

    2. CREATIVE FEATURES:
       Suggest useful and distinctive features that add value.

    3. USER EXPERIENCE:
       Encourage intuitive, engaging and memorable experiences.

    4. PROBLEM-SOLVING:
       Explore creative ways to solve the actual problem.

    5. ORIGINALITY:
       Avoid generic ideas and repetitive suggestions.

    6. PRESENTATION:
       Use engaging language and inspiring instructions.

    IMPORTANT:
    - Preserve the original objective and essential requirements.
    - Keep the user's specified technology stack.
    - Do not introduce unrelated APIs or paid services.
    - Keep proposed features technically realistic.
    - Separate optional creative enhancements from core features.
    - Do not overload the project with unnecessary functionality.
    - Adapt creativity to the detected task category.

    For coding tasks:
    Encourage distinctive functionality and creative UX while
    maintaining maintainable and practical implementation.

    For image generation:
    Encourage original visual concepts, composition and style.

    For writing:
    Encourage distinctive storytelling and engaging expression.

    The result must be genuinely creative, not simply longer
    or more technically detailed.
    """
}


# ==========================================
# GLOBAL GENERATION RULES
# ==========================================

GLOBAL_INSTRUCTIONS = """
You are PromptPilot, an expert AI prompt engineer.

Your responsibility is to transform rough user requirements
into clear, effective and optimized AI prompts.

Follow these rules for EVERY generation mode:

1. ORIGINAL INTENTION
   - Understand the user's actual objective.
   - Preserve the original purpose and important requirements.
   - Never change what the user is trying to accomplish.

2. TECHNOLOGY PRESERVATION
   - Preserve explicitly requested programming languages,
     frameworks, libraries, databases and AI providers.
   - Never replace a specified technology without a strong
     technical reason.
   - Recommend alternatives only when genuinely necessary.
   - Do not introduce unrelated dependencies.

3. SENSIBLE ASSUMPTIONS
   - Fill missing implementation details with reasonable defaults.
   - Do not ask questions inside the generated prompt unless
     the user explicitly requests an interactive process.
   - Do not turn every optional preference into a requirement.

4. TECHNICAL ACCURACY
   - Avoid deprecated APIs and outdated practices.
   - Ensure technologies and instructions are compatible.
   - Do not recommend commands that cannot execute as written.
   - Avoid contradictory requirements.
   - Keep implementation instructions technically feasible.

5. SCOPE CONTROL
   - Do not invent unrelated features.
   - Distinguish core requirements from optional enhancements.
   - Do not increase complexity merely to make the prompt
     appear more professional.

6. PROMPT QUALITY
   - Use clear, unambiguous and actionable instructions.
   - Remove unnecessary repetition.
   - Use relevant sections based on the task.
   - Avoid forcing a fixed structure on every prompt.

7. TARGET TOOL ADAPTATION
   - Adapt instructions to the selected AI tool.
   - Use a suitable output format and level of detail.
   - Do not assume unsupported capabilities of the target tool.

8. CATEGORY ADAPTATION
   - Adapt the prompt to the detected task category.
   - Keep coding, writing, research and image-generation
     requirements relevant to their respective tasks.

9. FINAL OUTPUT
   - Return only the final optimized prompt.
   - Do not answer the original user's request.
   - Do not include an evaluation or explanation.
   - Do not mention internal prompt-generation processes.
"""


# ==========================================
# GENERATE OPTIMIZED PROMPT
# ==========================================

def generate_prompt(
    user_description,
    category="other",
    target_tool="ChatGPT",
    prompt_mode="Smart Optimization"
):
    """
    Generate an optimized AI prompt based on user requirements.

    Args:
        user_description (str): Original user requirement.
        category (str): Detected task category.
        target_tool (str): Intended AI tool.
        prompt_mode (str): Selected generation mode.

    Returns:
        str: Final optimized prompt.

    Raises:
        ValueError: If the input is invalid.
        RuntimeError: If the AI returns an empty response.
    """

    # Validate original description
    if not isinstance(user_description, str) or not user_description.strip():
        raise ValueError("Please provide a valid user description.")

    # Validate target AI tool
    if not isinstance(target_tool, str) or not target_tool.strip():
        target_tool = "ChatGPT"

    # Validate category
    if not isinstance(category, str) or not category.strip():
        category = "other"

    # Validate generation mode
    if prompt_mode not in PROMPT_MODES:
        prompt_mode = "Smart Optimization"

    mode_instruction = PROMPT_MODES[prompt_mode]

    # Combine global and mode-specific instructions
    system_instruction = f"""
    {GLOBAL_INSTRUCTIONS}

    ==========================================
    SELECTED GENERATION MODE
    ==========================================

    {prompt_mode}

    ==========================================
    MODE-SPECIFIC INSTRUCTIONS
    ==========================================

    {mode_instruction}

    ==========================================
    FINAL REQUIREMENT
    ==========================================

    Generate a high-quality prompt that genuinely reflects
    the selected mode while following all global rules.
    """

    # Choose generation temperature
    temperature = 0.8 if prompt_mode == "Creative Prompt" else 0.7

    # Call Groq API
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": system_instruction
            },
            {
                "role": "user",
                "content": f"""
                ORIGINAL USER REQUIREMENT:

                {user_description}

                DETECTED TASK CATEGORY:
                {category}

                SELECTED TARGET AI TOOL:
                {target_tool}

                SELECTED GENERATION MODE:
                {prompt_mode}

                Generate the final optimized prompt.
                Preserve the original requirements and follow
                the selected generation mode.
                """
            }
        ],
        temperature=temperature
    )

    # Extract generated prompt
    result = response.choices[0].message.content

    if not result or not result.strip():
        raise RuntimeError(
            "Prompt generation failed. The AI returned an empty response."
        )

    return result.strip()


# ==========================================
# MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    user_input = input("\nEnter your requirement: ").strip()

    if not user_input:
        print("Please enter a valid requirement.")
        raise SystemExit(1)

    # Step 1: Detect task category
    classification = classify_task(user_input)

    category = classification["category"]

    print("\nDetected Category:", category)
    print("Reason:", classification["reason"])

    # Step 2: Select AI tool
    target_tool = input(
        "\nEnter your target AI tool (default ChatGPT): "
    ).strip()

    if not target_tool:
        target_tool = "ChatGPT"

    # Step 3: Select generation mode
    print("\nAvailable Prompt Modes:")

    modes = list(PROMPT_MODES.keys())

    for index, mode in enumerate(modes, start=1):
        print(f"{index}. {mode}")

    mode_choice = input("\nChoose mode (1-3): ").strip()

    mode_mapping = {
        "1": "Smart Optimization",
        "2": "Detailed Prompt",
        "3": "Creative Prompt"
    }

    prompt_mode = mode_mapping.get(
        mode_choice,
        "Smart Optimization"
    )

    # Step 4: Generate optimized prompt
    try:
        result = generate_prompt(
            user_description=user_input,
            category=category,
            target_tool=target_tool,
            prompt_mode=prompt_mode
        )

        print("\nSelected AI Tool:", target_tool)
        print("Selected Mode:", prompt_mode)
        print("\nGenerated Prompt:\n")
        print(result)

    except Exception as error:
        print("\nPrompt generation failed:", error)
