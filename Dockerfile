FROM python:3.11-slim
WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir -r requirements.txt
CMD ["bash", "-lc", "./run_test.sh input.py || true && tail -f /dev/null"]
