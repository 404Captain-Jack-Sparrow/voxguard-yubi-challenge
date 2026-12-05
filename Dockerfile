FROM python:3.11.11-slim
WORKDIR /app
COPY . .
RUN python -m compileall -q src
CMD ["python", "-m", "src.main", "--calls", "100000", "--output", "reports"]
