FROM python:3.13-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN python -c "from faster_whisper import WhisperModel; WhisperModel('base', device='cpu', compute_type='int8', download_root='/app/.whisper')"

COPY src/ src/

ENV PYTHONPATH=/app/src
ENV HF_HUB_OFFLINE=1

EXPOSE 8000

CMD ["uvicorn", "vidgen.main:app", "--host", "0.0.0.0", "--port", "8000"]
