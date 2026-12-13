"""
core/llm/chatbot_llm.py
Gemini-primary chatbot with Groq fallback
"""

from core.llm.provider import invoke_text


def invoke_chatbot(prompt, temperature=0.7, max_tokens=500):
    """Call Gemini first and automatically fall back to Groq."""
    return invoke_text(prompt, temperature=temperature, max_tokens=max_tokens)


if __name__ == "__main__":
    print("Testing chatbot model...")
    test_prompt = "Say 'Chatbot ready!' in one sentence."
    response = invoke_chatbot(test_prompt)
    print(f"Response: {response}")