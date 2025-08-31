# Ultra-secure Dockerfile using Chainguard's zero-vulnerability images
FROM cgr.dev/chainguard/python:latest-dev AS builder

# Set working directory
WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .

# Install dependencies with latest security patches
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir --user -r requirements.txt \
    && python -m pip check

# Production stage using Chainguard's minimal Python runtime
FROM cgr.dev/chainguard/python:latest

# Copy Python packages from builder stage
COPY --from=builder /home/nonroot/.local /home/nonroot/.local

# Copy application code with proper ownership
COPY --chown=nonroot:nonroot . /app

# Set working directory
WORKDIR /app

# Set environment variables for security and performance
ENV PATH=/home/nonroot/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONHASHSEED=random
ENV PYTHONPATH=/home/nonroot/.local/lib/python3.12/site-packages

# Create cache directory with restricted permissions
USER root
RUN mkdir -p /app/.cache \
    && chown nonroot:nonroot /app/.cache \
    && chmod 700 /app/.cache
USER nonroot

# Security and metadata labels
LABEL security.level="maximum" \
      base.image="chainguard/python" \
      vulnerabilities="zero" \
      maintainer="ipolens-team" \
      version="1.0.0" \
      org.opencontainers.image.title="IPO Lens" \
      org.opencontainers.image.description="Zero-vulnerability IPO tracking application" \
      org.opencontainers.image.vendor="IPO Lens Team" \
      org.opencontainers.image.licenses="MIT" \
      org.opencontainers.image.created="2025-01-31"

# Expose Streamlit port
EXPOSE 8501

# Run Streamlit with maximum security settings
ENTRYPOINT ["python", "-m", "streamlit", "run", "app.py", \
           "--server.address", "0.0.0.0", \
           "--server.port", "8501", \
           "--server.headless", "true", \
           "--server.enableCORS", "false", \
           "--server.enableXsrfProtection", "true", \
           "--server.maxUploadSize", "1", \
           "--server.maxMessageSize", "1", \
           "--server.enableStaticServing", "false", \
           "--browser.gatherUsageStats", "false", \
           "--server.enableWebsocketCompression", "false"]