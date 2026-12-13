FROM apache/superset:latest

USER root

# Force the global installer to inject the packages directly inside the internal venv path
RUN /usr/local/bin/pip install --no-cache-dir \
    --target=/app/.venv/lib/python3.10/site-packages \
    "duckdb>=0.10.2,<0.11" "duckdb-engine>=0.17.0" openpyxl

# Inject our custom security override configuration profile
COPY --chmod=777 superset_config.py /app/
ENV SUPERSET_CONFIG_PATH /app/superset_config.py

USER superset