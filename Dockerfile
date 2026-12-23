FROM python:3.14.11-slim-bookworm@sha256:b295aff0442bf828c71e01c8e6f4eab2076635fd84acc31099132efda6baffb7

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /srv/mesa
COPY pyproject.toml requirements-test.txt ./
COPY app ./app
RUN python -m pip install -r requirements-test.txt \
    && python -m pip install --no-deps '.[test]' \
    && python -m pip check

COPY alembic.ini README.md constitution.md ./
COPY migrations ./migrations
COPY specs ./specs
COPY tests ./tests

USER 10001:10001
EXPOSE 8000
# Uvicorn incluiría la query de búsqueda en su access log predeterminado.
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
