FROM python:3.14-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/app/src
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --disable-pip-version-check --no-cache-dir --only-binary=:all: --require-hashes -r requirements.txt \
    && useradd --uid 10001 --no-create-home hub \
    && mkdir -p /app/var && chown hub:hub /app/var
COPY src/ src/
COPY config/settings.toml config/
USER 10001:10001
VOLUME ["/app/var"]
HEALTHCHECK --interval=5m --timeout=60s --start-period=20m --retries=2 CMD ["python","-m","threatfeed.cli","status","--healthcheck"]
CMD ["python","-m","threatfeed.worker"]
