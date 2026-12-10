# SmartGrama AI
Rural manufacturing ERP and marketplace with Tamil/English UI, demand forecasting and AI assistant.

## Render deployment
Create a Python Web Service from this repository (root directory blank). Build: `pip install -r requirements.txt`. Start: `uvicorn main:app --host 0.0.0.0 --port $PORT`. Health check: `/api/health`. Set PYTHON_VERSION=3.11.11, MONGO_URI (Atlas connection), DATABASE_NAME=smartgrama_db, JWT_SECRET (random secret), AI_PROVIDER=groq, GROQ_API_KEY and GROQ_MODEL (an active model from your Groq account). Never commit secrets. The frontend is served by FastAPI. Register a new demo account on the deployed site; local records are not migrated. Use synthetic records only. The cloud assistant sends relevant recent ERP context and summary to the configured AI provider. Low-stock calculations stay in the backend. Forecasts are estimates. This is an MVP, not production-hardened; ERP inputs and rate limiting need further hardening.

## Local run
Copy .env.example to .env and set a strong JWT_SECRET. Install requirements and run `uvicorn main:app --host 127.0.0.1 --port 8081`. Open http://127.0.0.1:8081. Local AI requires Ollama and qwen2.5:3b. 
