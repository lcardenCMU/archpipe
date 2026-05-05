FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# manifest.schema.json is a verbatim vendored copy of
# schemas/handoff/manifest.schema.json from the parent repo.
# Spike-only convenience: the `docker build ./producer` context cannot
# see files outside ./producer. Production ArchPipe will share schemas
# from /opt/archpipe/.
COPY manifest.schema.json /app/manifest.schema.json
COPY producer.py /app/producer.py

CMD ["python", "/app/producer.py"]
