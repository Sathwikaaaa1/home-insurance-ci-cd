FROM python:3.11-slim 
#downloads lightweight linux OS with Python 3.11
WORKDIR /app
#creates a folder named /app and everything works in it

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
#installs all the python packagaes inside the conatiner's python
COPY . .
#copies all project files
ENV PYTHONUNBUFFERED=1
#ensures python prints logs in docker logs
EXPOSE 8000

# Test / build stage (used by CI and wheel-building)
FROM python:3.11-slim AS test

WORKDIR /app

COPY requirements.txt requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements.txt -r requirements-dev.txt

COPY . .

#Flask app
#CMD ["flask", "--app", "insurance.flask_app", "run", "--host=0.0.0.0", "--port=5000"]

#FastAPI app
ENV PYTHONUNBUFFERED=1
CMD ["uvicorn", "insurance.fastapi_app:app", "--host", "0.0.0.0", "--port", "8000"]