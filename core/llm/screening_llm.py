"""
core/llm/screening_llm.py
Gemini-primary resume screening with Groq fallback
"""

from core.llm.provider import invoke_text


def invoke_llm(prompt, temperature=0.7, max_tokens=500, response_schema=None, force_groq=False):
    """Call the configured primary provider and fall back to Groq."""
    return invoke_text(
        prompt,
        temperature=temperature,
        max_tokens=max_tokens,
        response_schema=response_schema,
        force_groq=force_groq,
    )


if __name__ == "__main__":
    print("Testing model...")
    test_prompt = "Say 'Model ready!' in one sentence."
    response = invoke_llm(test_prompt)
    print(f"Response: {response}")