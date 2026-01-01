# Use lightweight Python image
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Copy frontend requirements
COPY requirements.txt .

# Install Streamlit dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy frontend source code
COPY . .

# Expose Streamlit port
EXPOSE 8501

# Run Streamlit app
CMD ["streamlit", "run", "streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0"]
