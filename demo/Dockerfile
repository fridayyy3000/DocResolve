FROM python:3.11-slim

WORKDIR /app

COPY demo/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY demo/main.py demo/demo_benchmarks.py demo/fetch_benchmarks.py ./
COPY demo/pipeline/ ./pipeline/
COPY demo/static/ ./static/
COPY policy_pack/ /policy_pack/

ENV PYTHONUNBUFFERED=1
ENV PORT=8000
ENV DOCRESOLVE_POLICY_PACK=/policy_pack

EXPOSE 8000

# Build from the repository root:  docker build -f demo/Dockerfile -t docresolve-demo .
# Run with your key:               docker run -p 8000:8000 -e NVIDIA_API_KEY=... docresolve-demo
CMD exec uvicorn main:app --host 0.0.0.0 --port ${PORT}
