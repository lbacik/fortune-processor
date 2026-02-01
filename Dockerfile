FROM python:3.11

COPY . /opt/app
WORKDIR /opt/app

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

RUN curl -sSL https://install.python-poetry.org | python3 -

RUN ~/.local/bin/poetry config virtualenvs.create false && \
    ~/.local/bin/poetry install

    #    --no-interaction --no-ansi

ENV FORTUNE_API="http://fortune-api:8080"
ENV INDEX="fortune"
ENV PG_DSN="postgresql://postgres:postgres@pgv:5432/fortune"
ENV LLM_HOST=ollama
ENV LLM_PORT=11434
ENV EMBEDDINGS_MODEL="nomic-embed-text"

# ENTRYPOINT ["fes"]
