# On-device document assistant

1. Install Python 3.10+ and Ollama (https://ollama.com).
2. `ollama pull granite3.3:2b` and `ollama pull nomic-embed-text`
3. `pip install -r requirements.txt`
4. Put your PDF in this folder as `document.pdf`.
5. `streamlit run app.py`

Testing: fill `questions.csv`, then follow the notes at the top of `evaluate.py`.
