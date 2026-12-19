
from backend.database.db import (
    initialize_database,
    save_prompt,
    get_prompt_history,
    save_feedback
)

print("Starting PromptPilot database tests...")

# Initialize database
initialize_database()

# Test 1: Save a prompt
prompt_id = save_prompt(
    original_prompt="Create a student management system",
    generated_prompt="Build a student management system using Python.",
    refined_prompt="Build a complete student management system using Python and SQLite.",
    category="coding",
    target_tool="ChatGPT",
    evaluation_score=85
)

print("\n1. Prompt saved successfully!")
print("Prompt ID:", prompt_id)

# Test 2: Retrieve prompt history
history = get_prompt_history()

print("\n2. Retrieved Prompt History:")

for prompt in history:
    print("ID:", prompt["id"])
    print("Original:", prompt["original_prompt"])
    print("Category:", prompt["category"])
    print("Evaluation Score:", prompt["evaluation_score"])

# Test 3: Save feedback
feedback_id = save_feedback(
    prompt_id=prompt_id,
    rating=5,
    feedback="The generated prompt was very useful."
)

print("\n3. Feedback saved successfully!")
print("Feedback ID:", feedback_id)

print("\nAll database tests completed successfully!")
