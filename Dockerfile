FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY main.py ./
COPY src/ ./src/
COPY assets/fxrates.xls assets/dummy_transactions.csv ./assets/

ENTRYPOINT ["python", "main.py"]
CMD ["assets/dummy_transactions.csv"]
