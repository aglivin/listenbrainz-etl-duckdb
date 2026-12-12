FROM python:3.12-slim

RUN useradd --create-home --uid 1000 app
WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY src ./src
COPY sql ./sql
RUN pip install --no-cache-dir . && mkdir data && chown app:app data
USER app
ENTRYPOINT ["listenbrainz-etl"]
CMD ["run"]
