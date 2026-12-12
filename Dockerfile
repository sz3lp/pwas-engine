# Air-Gapped Chemical Compliance Engine
# Fully deterministic statutory engine for WA RCW 70A.350 / MN § 116.943
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    OFFLINE_MODE=1 \
    HF_HUB_OFFLINE=1

WORKDIR /app

# Install system dependencies for PDF processing and WeasyPrint/reportlab
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libgomp1 \
    libpango-1.0-0 \
    libpangoft2-1.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Install Python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir fastapi uvicorn python-multipart

# Copy application source
COPY . .

# Install package in editable/local mode
RUN pip install --no-cache-dir -e .

EXPOSE 8000

CMD ["uvicorn", "api.server:app", "--host", "0.0.0.0", "--port", "8000"]
