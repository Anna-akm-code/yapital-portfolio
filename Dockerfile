FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml ./
COPY yapital ./yapital
RUN python -m pip install --no-cache-dir . && python -m yapital demo > /dev/null
USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "yapital.api:app", "--host", "0.0.0.0", "--port", "8000"]
