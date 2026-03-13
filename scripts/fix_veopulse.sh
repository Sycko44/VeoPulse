#!/bin/bash
set -euo pipefail
echo "=== VEOPULSE FIX $(date) ==="
mkdir -p /opt/veopulse /var/www/html/veopulse
cat > /opt/veopulse/main.py << 'PYEOF'
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import os, math
app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
@app.get("/veopulse/health")
async def health(): return {"status":"ok","service":"veopulse"}
@app.get("/veopulse")
async def root():
    f="/var/www/html/veopulse/index.html"
    return FileResponse(f) if os.path.exists(f) else {"status":"VeoPulse OK"}
@app.post("/veopulse/analyze")
async def analyze(request: Request):
    data=await request.json()
    samples=data.get("samples",[]);n=data.get("total_samples",0);duration=data.get("duration_ms",0)
    accels=[s for s in samples if s.get("type")=="accel"];avg=peak=0
    if accels:
        mags=[math.sqrt(s.get("x",0)**2+s.get("y",0)**2+s.get("z",0)**2) for s in accels]
        avg=sum(mags)/len(mags);peak=max(mags)
    try:
        import ollama as ol
        r=ol.chat(model="llama3",messages=[{"role":"user","content":f"Analyse mouvement: {n} samples, intensite {round(avg,2)}. 2 phrases francais."}])
        return {"analysis":r["message"]["content"],"engine":"ollama"}
    except:
        return {"analysis":f"Mouvement {'repos' if avg<1 else 'modere' if avg<5 else 'intense'} {round(avg,1)} m/s2.","engine":"fallback"}
PYEOF
cat > /etc/systemd/system/veopulse.service << 'SVCEOF'
[Unit]
Description=VeoPulse FastAPI
After=network.target
[Service]
User=ubuntu
WorkingDirectory=/opt/veopulse
ExecStart=/usr/local/bin/uvicorn main:app --host 0.0.0.0 --port 8001
Restart=always
RestartSec=5
[Install]
WantedBy=multi-user.target
SVCEOF
systemctl daemon-reload && systemctl enable veopulse && systemctl restart veopulse
sed -i 's|:8000|:8001|g' /etc/nginx/sites-available/veopulse 2>/dev/null || true
nginx -t && systemctl reload nginx
sleep 4
curl -sf http://localhost:8001/veopulse/health && echo " VEOPULSE UP" || echo " VEOPULSE KO"
