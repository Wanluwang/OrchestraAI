# 1. Use Python 3.13 slim image
FROM python:3.13-slim

# 2. Configure Python environment
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1

# 3. Set working directory
WORKDIR /app

# 4. Install Python dependencies
COPY requirements.txt .
RUN python -m pip install --upgrade pip \
    && pip install -r requirements.txt

# 5. Copy application code and configuration
COPY src/ ./src/
COPY config/ ./config/

# 6. Create runtime directories
RUN mkdir -p data logs models

# 7. Expose application port
EXPOSE 8000

# 8. Start FastAPI
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]