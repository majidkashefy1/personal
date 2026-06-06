FROM python:3.11-slim

WORKDIR /app

# Copy only requirements first
COPY requirements.txt .

# Install dependencies
RUN pip install -r requirements.txt

# Now copy the rest
COPY . .

CMD ["python", "bot.py"]
