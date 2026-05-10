# Workflow: Automation Discovery

## Objective
Collect business context from a business owner via a hosted web app and generate a
ranked automation opportunity report emailed to sushanth@avlokai.com.

## Inputs Required
- ANTHROPIC_API_KEY (from console.anthropic.com)
- SENDGRID_API_KEY (from app.sendgrid.com)
- Cloudflare Tunnel name and domain (from Cloudflare Zero Trust dashboard)

## Running Locally

### Backend
```bash
cd backend
cp .env.example .env          # fill in API keys
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
cp .env.example .env.local    # set VITE_API_URL=http://localhost:8000
npm install
npm run dev
```

Open http://localhost:5173 to test. Both must be running simultaneously.

## Running Tests

### Backend (from project root)
```bash
python -m pytest backend/tests/ -v
```

### Frontend
```bash
cd frontend && npm test
```

## Production Deployment

### Backend (VPS)
```bash
pip install -r backend/requirements.txt

# Create a systemd service at /etc/systemd/system/autodiscovery.service:
# [Unit]
# Description=Automation Discovery Backend
# [Service]
# WorkingDirectory=/path/to/project
# ExecStart=uvicorn backend.main:app --host 127.0.0.1 --port 8000
# Restart=always
# [Install]
# WantedBy=multi-user.target

systemctl enable autodiscovery
systemctl start autodiscovery

# Cloudflare Tunnel (exposes localhost:8000 to the internet, zero open ports):
cloudflared tunnel run --url http://localhost:8000 <tunnel-name>
```

Set `ALLOWED_ORIGIN` in `backend/.env` to your exact Cloudflare Pages URL (no trailing slash).

### Frontend (Cloudflare Pages)
1. Push repo to GitHub
2. Go to Cloudflare Pages → Create project → Connect GitHub repo
3. Build settings:
   - Build command: `cd frontend && npm install && npm run build`
   - Output directory: `frontend/dist`
4. Environment variable: `VITE_API_URL=https://your-tunnel-domain.com`
5. Deploy

## Tuning the Questions
Edit `backend/prompts.py` → `SYSTEM_PROMPT` to adjust question strategy, phases, or tone.
No code changes required — just update the prompt and restart the backend.

## Tuning the Report Format
Edit `backend/prompts.py` → `REPORT_PROMPT` to change what appears in the email.

## Cost per Session
~$0.04 (Haiku 4.5 for both conversation and report). SendGrid free tier: 100 emails/day.

## Troubleshooting

| Problem | Fix |
|---|---|
| CORS error in browser | Check ALLOWED_ORIGIN matches CF Pages URL exactly (no trailing slash) |
| Email not arriving | Check SendGrid activity feed; verify from_email domain in SendGrid |
| Stream drops through tunnel | Ensure `X-Accel-Buffering: no` header passes through cloudflared |
| Chat starts mid-sentence | Backend may have restarted mid-session; user refreshes to start over |
| Report is too generic | Extend Phase 2 questions in SYSTEM_PROMPT for more depth |
