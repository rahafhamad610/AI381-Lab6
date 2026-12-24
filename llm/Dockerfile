# CPU-only Option B image. Keep GPU drivers and the temporary server key out of GHCR.
FROM ollama/ollama:0.40.21 AS upstream

FROM ubuntu:24.04 AS cpu
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates libopenblas0 \
    && rm -rf /var/lib/apt/lists/*
COPY --from=upstream /usr/bin/ollama /usr/bin/ollama
COPY --from=upstream /usr/lib/ollama/*.so* /usr/lib/ollama/
COPY --from=upstream /usr/lib/ollama/GO_LICENSE /usr/lib/ollama/llama-server /usr/lib/ollama/
ENV OLLAMA_KEEP_ALIVE=-1 OLLAMA_NUM_PARALLEL=2 OLLAMA_CONTEXT_LENGTH=4096
ENTRYPOINT ["/usr/bin/ollama"]
CMD ["serve"]

FROM cpu AS download
ARG MODEL=qwen2.5:3b
RUN set -eu; ollama serve & pid=$!; trap 'kill "$pid"' EXIT; \
    for i in $(seq 1 30); do ollama list && break; sleep 1; done; \
    for delay in 2 5 10; do ollama pull "$MODEL" && break; sleep "$delay"; done; \
    ollama show "$MODEL"; ollama run "$MODEL" "Reply with only OK."

FROM cpu
COPY --from=download /root/.ollama/models /root/.ollama/models
ENV OLLAMA_HOST=0.0.0.0:11434
EXPOSE 11434
