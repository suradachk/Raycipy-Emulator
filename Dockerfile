FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code and data
COPY . .

# Ports:
#   80/tcp: HTTP Server (serverlist.xml)
#   2180/tcp: Login Server
#   2180/udp: Login UDP Echo
#   2181/tcp: Game Server
#   2181/udp: Game UDP Echo
EXPOSE 80/tcp 2180/tcp 2180/udp 2181/tcp 2181/udp

CMD ["python", "main.py"]
