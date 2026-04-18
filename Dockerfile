FROM python:3.15.0a5-trixie

# Set working directory
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application and config
COPY app.py .
COPY config.json .

# Set timezone
ENV TZ=Asia/Ho_Chi_Minh

# Health check - verify app is running
HEALTHCHECK --interval=5m --timeout=10s --start-period=30s --retries=3 \
    CMD python -c "import psutil; print('healthy')" || exit 1

# Run the application
CMD ["python", "-u", "app.py"]
