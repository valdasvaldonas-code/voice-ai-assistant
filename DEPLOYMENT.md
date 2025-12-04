# 🚀 Deployment Guide

Production deployment options for Voice AI Assistant.

## 📋 Pre-Deployment Checklist

- [ ] API keys configured in environment variables
- [ ] `.env` file NOT committed to git
- [ ] CORS origins restricted to your domain
- [ ] HTTPS/TLS certificates ready
- [ ] Rate limiting configured
- [ ] Error logging setup
- [ ] Backup strategy for memories
- [ ] Health check endpoints tested

## 🌐 Deployment Options

### 1. Railway (Recommended - Easiest)

**Pros**: Simple, auto-deploy from git, free tier available

**Steps**:

1. **Prepare for Railway**:
   ```bash
   # Create Procfile
   echo "web: uvicorn backend.main:app --host 0.0.0.0 --port $PORT" > Procfile
   ```

2. **Push to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin <your-repo-url>
   git push -u origin main
   ```

3. **Deploy on Railway**:
   - Go to [railway.app](https://railway.app)
   - Connect GitHub repo
   - Add environment variables from `.env`
   - Deploy!

4. **Serve Frontend**:
   - Option A: Use Railway static hosting
   - Option B: Use Vercel/Netlify for frontend
   - Update `API_BASE_URL` in `frontend/app.js`

**Cost**: $5/month after free tier

---

### 2. Heroku

**Pros**: Mature platform, easy scaling

**Steps**:

1. **Install Heroku CLI**:
   ```bash
   # Download from: https://devcenter.heroku.com/articles/heroku-cli
   ```

2. **Create Heroku app**:
   ```bash
   heroku create your-app-name
   ```

3. **Add Procfile** (same as Railway)

4. **Set environment variables**:
   ```bash
   heroku config:set OPENAI_API_KEY=sk-your-key
   heroku config:set GEMINI_API_KEY=your-key
   # ... etc
   ```

5. **Deploy**:
   ```bash
   git push heroku main
   ```

6. **Open app**:
   ```bash
   heroku open
   ```

**Cost**: $7/month (Eco dyno)

---

### 3. DigitalOcean App Platform

**Pros**: Affordable, good performance

**Steps**:

1. **Push to GitHub**

2. **Create App on DigitalOcean**:
   - Go to [cloud.digitalocean.com](https://cloud.digitalocean.com)
   - Create new App
   - Connect GitHub repo

3. **Configure**:
   - Build command: `pip install -r requirements.txt`
   - Run command: `uvicorn backend.main:app --host 0.0.0.0 --port 8080`
   - Add environment variables

4. **Deploy frontend separately** (Static site)

**Cost**: $5/month

---

### 4. AWS (EC2 + S3)

**Pros**: Full control, scalable

**Steps**:

1. **Launch EC2 instance** (Ubuntu 22.04)

2. **SSH into instance**:
   ```bash
   ssh -i your-key.pem ubuntu@your-instance-ip
   ```

3. **Install dependencies**:
   ```bash
   sudo apt update
   sudo apt install python3-pip nginx
   ```

4. **Clone project**:
   ```bash
   git clone <your-repo>
   cd voice-ai-assistant
   pip3 install -r requirements.txt
   ```

5. **Setup systemd service**:
   ```bash
   sudo nano /etc/systemd/system/voiceai.service
   ```

   ```ini
   [Unit]
   Description=Voice AI Assistant
   After=network.target

   [Service]
   User=ubuntu
   WorkingDirectory=/home/ubuntu/voice-ai-assistant
   Environment="PATH=/home/ubuntu/.local/bin"
   EnvironmentFile=/home/ubuntu/voice-ai-assistant/.env
   ExecStart=/usr/local/bin/uvicorn backend.main:app --host 0.0.0.0 --port 8000

   [Install]
   WantedBy=multi-user.target
   ```

6. **Configure Nginx**:
   ```bash
   sudo nano /etc/nginx/sites-available/voiceai
   ```

   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       location / {
           root /home/ubuntu/voice-ai-assistant/frontend;
           index index.html;
       }

       location /api {
           proxy_pass http://localhost:8000;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection 'upgrade';
           proxy_set_header Host $host;
           proxy_cache_bypass $http_upgrade;
       }

       location /static {
           proxy_pass http://localhost:8000;
       }
   }
   ```

7. **Enable and start**:
   ```bash
   sudo systemctl enable voiceai
   sudo systemctl start voiceai
   sudo ln -s /etc/nginx/sites-available/voiceai /etc/nginx/sites-enabled/
   sudo systemctl restart nginx
   ```

8. **Setup SSL with Let's Encrypt**:
   ```bash
   sudo apt install certbot python3-certbot-nginx
   sudo certbot --nginx -d your-domain.com
   ```

**Cost**: ~$5-10/month (t2.micro)

---

### 5. Docker Deployment

**Pros**: Portable, consistent environment

1. **Create Dockerfile**:
   ```dockerfile
   FROM python:3.11-slim

   WORKDIR /app

   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt

   COPY backend ./backend
   COPY frontend ./frontend
   COPY static ./static

   EXPOSE 8000

   CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
   ```

2. **Create docker-compose.yml**:
   ```yaml
   version: '3.8'

   services:
     voiceai:
       build: .
       ports:
         - "8000:8000"
       env_file:
         - .env
       volumes:
         - ./static:/app/static
         - ./memories.json:/app/memories.json
       restart: unless-stopped

     nginx:
       image: nginx:alpine
       ports:
         - "80:80"
       volumes:
         - ./frontend:/usr/share/nginx/html
         - ./nginx.conf:/etc/nginx/conf.d/default.conf
       depends_on:
         - voiceai
   ```

3. **Deploy**:
   ```bash
   docker-compose up -d
   ```

---

## 🔐 Production Security

### 1. Environment Variables

**Never commit `.env` to git!**

```bash
# .gitignore
.env
.env.local
.env.production
```

### 2. CORS Configuration

Update `backend/main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://yourdomain.com",
        "https://www.yourdomain.com"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
)
```

### 3. Rate Limiting

Add to `backend/main.py`:

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/api/voice-query")
@limiter.limit("10/minute")  # Max 10 requests per minute
async def voice_query(...):
    ...
```

### 4. Input Validation

```python
from fastapi import File, UploadFile
from pydantic import validator

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

@app.post("/api/voice-query")
async def voice_query(audio: UploadFile = File(...)):
    # Validate file size
    audio_bytes = await audio.read()
    if len(audio_bytes) > MAX_FILE_SIZE:
        raise HTTPException(400, "File too large")

    # Validate file type
    if audio.content_type not in ["audio/webm", "audio/wav", "audio/mpeg"]:
        raise HTTPException(400, "Invalid audio format")
```

### 5. HTTPS/SSL

**Let's Encrypt (Free)**:
```bash
sudo certbot --nginx -d yourdomain.com
```

**Or use Cloudflare** for free SSL + CDN

### 6. Logging

Update `backend/main.py`:

```python
import logging
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler(
    'voiceai.log',
    maxBytes=10000000,
    backupCount=3
)
logging.basicConfig(
    handlers=[handler],
    level=logging.INFO,
    format='%(asctime)s %(levelname)s: %(message)s'
)
```

---

## 📊 Monitoring

### Health Checks

```python
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "stt": check_stt_service(),
            "tts": check_tts_service(),
            "llm": check_llm_service()
        }
    }
```

### Uptime Monitoring

Use services like:
- [UptimeRobot](https://uptimerobot.com) (Free)
- [Pingdom](https://pingdom.com)
- [Better Stack](https://betterstack.com)

---

## 💾 Database Migration (Post-MVP)

### From JSON to PostgreSQL

```python
# Install
pip install psycopg2-binary sqlalchemy

# backend/database.py
from sqlalchemy import create_engine, Column, String, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class Memory(Base):
    __tablename__ = "memories"
    id = Column(String, primary_key=True)
    user_id = Column(String, index=True)
    content = Column(String)
    timestamp = Column(DateTime)
    active = Column(Boolean)

Base.metadata.create_all(engine)
```

---

## 🌍 CDN Setup

### For Static Assets (Audio files)

1. **AWS S3 + CloudFront**:
   ```python
   import boto3

   s3 = boto3.client('s3')
   s3.upload_file('audio.mp3', 'bucket', 'audio.mp3')
   url = f"https://cdn.yourdomain.com/audio.mp3"
   ```

2. **Cloudflare R2** (cheaper):
   - Similar to S3
   - Better pricing
   - Free egress

---

## 📈 Scaling Strategies

### Horizontal Scaling

1. **Load Balancer** (Nginx/HAProxy)
2. **Multiple backend instances**
3. **Shared Redis** for session storage
4. **PostgreSQL** for memories

### Vertical Scaling

- Increase CPU/RAM on single instance
- Good for <1000 concurrent users

### Serverless Option

**AWS Lambda + API Gateway**:
- Pay per request
- Auto-scaling
- No server management

---

## 💰 Cost Optimization

### 1. Use Free Tiers
- Google Gemini (Free LLM)
- Vercel/Netlify (Free frontend hosting)
- Railway (Free tier)

### 2. Cache Responses
```python
from functools import lru_cache

@lru_cache(maxsize=100)
def get_common_responses(query):
    # Cache common queries
    ...
```

### 3. Batch Processing
- Queue audio files
- Process in batches
- Reduce API calls

### 4. Optimize Audio
```bash
# Compress audio before TTS
ffmpeg -i input.mp3 -b:a 64k -ar 22050 output.mp3
```

---

## 🔄 CI/CD Pipeline

### GitHub Actions

`.github/workflows/deploy.yml`:

```yaml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2

      - name: Deploy to Railway
        run: |
          curl -X POST ${{ secrets.RAILWAY_WEBHOOK_URL }}

      - name: Run tests
        run: |
          pip install -r requirements.txt
          pytest
```

---

## 📞 Support & Maintenance

### Backup Strategy

```bash
# Daily backup script
#!/bin/bash
DATE=$(date +%Y%m%d)
cp memories.json backups/memories_$DATE.json
# Upload to S3
aws s3 cp memories.json s3://backups/memories_$DATE.json
```

### Update Strategy

1. **Test in staging**
2. **Database migrations** (if any)
3. **Rolling deployment** (zero downtime)
4. **Rollback plan**

---

**Production Ready!** 🚀
