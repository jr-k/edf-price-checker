FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY edf-price-checker.py .

# Expose the port defined in .env (defaulting to 9494 in the script/env)
EXPOSE 9494

# The application expects a CSV file at /tmp/edf
# Ensure to mount it when running the container:
# docker run -v /path/to/edf-data:/tmp/edf -p 9494:9494 edf-price-checker

CMD ["python", "-u", "edf-price-checker.py"]
