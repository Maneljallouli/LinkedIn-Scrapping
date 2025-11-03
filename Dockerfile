# =============================
# 🧱 Base image
# =============================
FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive

# =============================
# 📦 Installer dépendances système nécessaires à Chrome Headless
# =============================
RUN apt-get update && apt-get install -y \
    wget \
    unzip \
    curl \
    gnupg \
    ca-certificates \
    libglib2.0-0 \
    libnss3 \
    libfontconfig1 \
    libx11-6 \
    libxkbfile1 \
    libxcomposite1 \
    libxcursor1 \
    libxdamage1 \
    libxrandr2 \
    libasound2 \
    libatk1.0-0 \
    libcups2 \
    libdbus-1-3 \
    libdrm2 \
    libgbm1 \
    libgtk-3-0 \
    libpango-1.0-0 \
    libxss1 \
    fonts-liberation \
    libatk-bridge2.0-0 \
    libx11-xcb1 \
    libxi6 \
    libpangocairo-1.0-0 \
    && rm -rf /var/lib/apt/lists/*

# =============================
# 🧩 Installer Google Chrome stable
# =============================
RUN wget -q -O /tmp/google-chrome.deb https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb \
    && apt-get update && apt-get install -y /tmp/google-chrome.deb \
    && rm /tmp/google-chrome.deb

# Lien symbolique pour compatibilité avec Selenium
RUN ln -sf /usr/bin/google-chrome-stable /usr/bin/google-chrome

# =============================
# 📁 Configuration de l’environnement Python
# =============================
WORKDIR /app

# Copier requirements et installer dépendances
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copier le reste du code
COPY . /app

# =============================
# 🌐 Exposer le port de FastAPI
# =============================
EXPOSE 8000

# =============================
# 🚀 Commande de démarrage
# =============================
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
