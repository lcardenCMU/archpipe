FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# manifest.schema.json is a verbatim vendored copy of
# schemas/handoff/manifest.schema.json from the parent repo. Same
# spike-only pattern as the producer; production ArchPipe will share
# schemas via /opt/archpipe.
COPY manifest.schema.json /app/manifest.schema.json
COPY consumer.py /app/consumer.py

CMD ["python", "/app/consumer.py"]
