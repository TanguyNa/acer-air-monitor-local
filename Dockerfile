FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY core core
COPY integrations integrations
COPY main.py .
CMD ["python","-u","main.py","--config","/data/config.yaml"]
