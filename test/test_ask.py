# test/test_ask.py

import sys
import os

# Append project root to PYTHONPATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.ask import ask_question

def test_ask_question():
    question = "Summarize the document"
    response = ask_question(question)

    assert isinstance(response, str), "Response should be a string"
    assert "📌 **Answer:**" in response, "Formatted answer section missing"
    assert "📚 **Sources:**" in response, "Formatted sources section missing"
    print("\n✅ Test Passed.\n")
    print(response)

if __name__ == "__main__":
    test_ask_question()