FROM python:3.14-slim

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

# Run the application
CMD ["python", "-u", "app.py"]
