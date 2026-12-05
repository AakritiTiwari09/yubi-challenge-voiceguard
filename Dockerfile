
FROM python:3.13.5-slim-bookworm

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt .

RUN python -m pip install \
    --no-cache-dir \
    -r requirements.txt

COPY src/ src/
COPY tests/ tests/
COPY data/ data/
COPY dashboard/ dashboard/

RUN mkdir -p reports

RUN useradd --create-home voiceguard \
    && chown -R voiceguard:voiceguard /app

USER voiceguard

EXPOSE 8000

CMD ["python", "-m", "src.run"]
