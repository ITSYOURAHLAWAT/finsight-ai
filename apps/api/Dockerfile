# syntax=docker/dockerfile:1
# FinSight API image (also used by worker.py). Python 3.12 is the source of
# truth; local dev may run 3.10 — deps are pinned to ranges installing on both.

FROM python:3.12-slim AS runtime

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /srv/api

COPY pyproject.toml ./
COPY app ./app

# Install runtime deps only (no dev extras in the image). worker.py and the
# Alembic assets live OUTSIDE the `app` package, so `pip install .` does not
# include them — copy them explicitly below or the worker container cannot
# start (this was the Prompt 1 Docker failure: /srv/api/worker.py missing).
RUN pip install --no-cache-dir . \
    && rm -rf build ./*.egg-info \
    && useradd --create-home --uid 10001 finsight \
    && mkdir -p /srv/api/uploads

COPY --chown=finsight:finsight worker.py alembic.ini ./
COPY --chown=finsight:finsight alembic ./alembic
RUN chown -R finsight:finsight /srv/api/app /srv/api/uploads

USER finsight
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/v1/health', timeout=4)"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
