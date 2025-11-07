import ollama

# System prompt for initial answer
system_prompt = """
You are a helpful assistant specializing in precise reasoning.

Please answer in the following format:
Q: [restate the question]
Step-by-step:
1. [first step]
2. [second step]
3. [etc.]
A: [your final answer, in 2–3 sentences max, precise and clear]
Level: [beginner/intermediate/advanced/expert]
"""

# Verification prompt
verification_prompt_template = """
You are a careful fact-checker. Review this answer for accuracy and logic errors:

{answer}

If you find any errors, provide the corrected answer in the same format.
If it's correct, respond with "VERIFIED" followed by the original answer.
Show your verification reasoning.
"""

# List of challenging questions
questions = [
    """
"""

    # Add more questions here
]


def extract_final_answer(answer_text):
    """Extract just the final answer for comparison"""
    # Simple extraction - you can make this more sophisticated
    if "A:" in answer_text:
        return answer_text.split("A:")[1].split("Level:")[0].strip()
    return answer_text


def get_answer_with_verification(question, model='llama3.1:8b'):
    """Get answer and verify it"""
    # Step 1: Get initial answer
    response = ollama.chat(
        model=model,
        messages=[
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': question}
        ]
    )
    initial_answer = response['message']['content']

    # Step 2: Verify the answer
    verification = ollama.chat(
        model=model,
        messages=[
            {'role': 'system', 'content': 'You are a careful fact-checker.'},
            {'role': 'user', 'content': verification_prompt_template.format(answer=initial_answer)}
        ]
    )
    verified_answer = verification['message']['content']

    return initial_answer, verified_answer


def get_consensus_answer(question, num_attempts=3, model='llama3.1:8b'):
    """Generate multiple answers and find consensus"""
    answers = []

    for i in range(num_attempts):
        print(f"  Attempt {i + 1}/{num_attempts}...", end='\r')
        response = ollama.chat(
            model=model,
            messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': question}
            ]
        )
        answers.append(response['message']['content'])

    print(" " * 50, end='\r')  # Clear the attempt counter
    return answers


# Main loop
for idx, q in enumerate(questions, 1):
    print(f"{'=' * 70}")
    print(f"QUESTION {idx}: {q}")
    print(f"{'=' * 70}\n")

    # Self-Consistency: Generate multiple attempts
    print("🔄 Generating multiple answers for consistency check...\n")
    attempts = get_consensus_answer(q, num_attempts=3)

    # Extract and compare final answers
    final_answers = [extract_final_answer(a) for a in attempts]

    print("📊 CONSENSUS CHECK:")
    for i, ans in enumerate(final_answers, 1):
        preview = ans[:100] + "..." if len(ans) > 100 else ans
        print(f"  Attempt {i}: {preview}")

    # Check if all answers are similar (simple check)
    if len(set(final_answers)) == 1:
        print("  ✅ All attempts agree!")
    else:
        print("  ⚠️  Answers differ - review needed")

    print(f"\n{'─' * 70}\n")

    # Show all attempts in detail
    for i, attempt in enumerate(attempts, 1):
        print(f"--- Attempt {i} (Full Response) ---")
        print(attempt)
        print()

    # Two-Step Verification on the first attempt
    print(f"{'─' * 70}")
    print("✓ Running verification on Attempt 1...\n")
    initial, verified = get_answer_with_verification(q)

    print("📋 INITIAL ANSWER:")
    print(initial)
    print(f"\n{'─' * 70}")
    print("🔍 VERIFICATION RESULT:")
    print(verified)

    print("\n" + "=" * 70 + "\n\n")