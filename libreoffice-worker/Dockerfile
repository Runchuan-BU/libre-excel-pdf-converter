FROM debian:bookworm-slim

ENV DEBIAN_FRONTEND=noninteractive

# Core deps: LibreOffice (without Java to avoid javaldx issues), Python, fonts
RUN apt-get update && apt-get install -y --no-install-recommends \
    libreoffice \
    libreoffice-calc \
    libreoffice-writer \
    ure \
    python3 python3-pip python3-uno \
    curl ca-certificates fontconfig \
    fonts-dejavu fonts-noto-cjk \
    && rm -rf /var/lib/apt/lists/*

# App code
WORKDIR /app
COPY app/ /app/app
COPY start.sh /usr/local/bin/start.sh
RUN chmod +x /usr/local/bin/start.sh \
    && pip3 install --break-system-packages --no-cache-dir fastapi uvicorn[standard] requests gql[requests] tenacity python-multipart

# Create user and directories as root, then we'll handle permissions in start script
RUN useradd -m -s /bin/bash lo

# We'll stay as root for now to avoid permission issues
ENV HOME=/home/lo
ENV LO_PROFILE=/home/lo/.config/libreoffice/4/user
EXPOSE 8080 2002

CMD ["/usr/local/bin/start.sh"]
