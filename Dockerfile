FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY input.py input_backup.py input_secure.py .
COPY report.json .

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID}
ENV PAYMENT_TOKEN=${PAYMENT_TOKEN}

# Run tests by default
CMD ["python", "auto_test.py"]
