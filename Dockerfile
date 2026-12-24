FROM python:3.12-slim

WORKDIR /app
COPY src ./src
COPY pyproject.toml .

ENV PYTHONPATH=/app/src
CMD ["python", "-c", "print('Biblioteca de event sourcing -- importe event_store no seu script.')"]
