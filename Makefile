run-backend:
	.venv/Scripts/python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

run-frontend:
	.venv/Scripts/python.exe -m streamlit run streamlit_app.py --server.port 8501

test:
	.venv/Scripts/python.exe -m pytest
