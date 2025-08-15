# test_load.py

import sys
import os

# Append project root to PYTHONPATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.load_documents import load_and_split

chunks = load_and_split("test/test_files/Manoj_Nehra_Resume.pdf")  # Change this path to a valid file
for i, chunk in enumerate(chunks[:5]):
    print(f"\n--- Chunk {i+1} ---\n{chunk[:300]}...")