FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir huggingface_hub

COPY main.py entrypoint.py ./
COPY utils/ ./utils/
COPY lora/ ./lora/

ENV PYTHONUNBUFFERED=1

ENTRYPOINT ["python", "entrypoint.py"]
