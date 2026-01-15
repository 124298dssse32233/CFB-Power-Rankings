# CFB Power Index - Quick Reference Guide

## 🚀 Get Started in 3 Steps

### Step 1: Extract the Project
```bash
# Extract the downloaded folder
cd cfb-power-index
```

### Step 2: Run the Quickstart Script
```bash
# Make it executable (if needed)
chmod +x quickstart.sh

# Run it!
./quickstart.sh
```

### Step 3: Open Your Browser
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

That's it! Everything is already configured with your CFBD API key.

---

## 📝 Your API Keys

Already configured in `backend/.env`:
```
CFBD_API_KEY=B00unswoEaWTXXwFkDloirIWUGS77QUack6+obwEBJqYWY1GJ9Qm20eH1F/AK5Fl
```

**Optional** - Add for AI narratives:
```
ANTHROPIC_API_KEY=your_key_here
```

---

## 🎯 Common Commands

### Fetch Latest Data
```bash
cd backend
python -m app.services.cfbd_service --year 2025
```

### Generate Rankings
```python
from app.models.elo_system import EloRatingSystem
from app.services.cfbd_service import CFBDService

cfbd = CFBDService()
elo = EloRatingSystem()

games = cfbd.fetch_all_divisions(2025)
elo.process_season(games[games['completed']])
rankings = elo.get_rankings()
print(rankings.head(25))
```

### Test Predictions
```python
# Compare any two teams
prediction = elo.predict_game("Montana", "Alabama", neutral=False)
print(f"{prediction['home_team']} wins {prediction['home_win_prob']}% of the time")
```

---

## 🏗️ What's Built

### Backend (Python/FastAPI) ✅
- ✅ Advanced Elo rating system with MOV
- ✅ Cross-division calibration (Bradley-Terry)
- ✅ CFBD data collection service
- ✅ AI narrative generation (Anthropic)
- ✅ REST API with documentation
- ✅ Docker support

### Frontend (React/TypeScript) 🚧
- ✅ Beautiful UI foundation
- ✅ Custom design system
- ✅ Responsive layout
- ⏳ Full component library (you can expand!)
- ⏳ Real-time data integration (easy to add!)

---

## 🎨 Customize the UI

The frontend is built with:
- **React 18** + TypeScript
- **Tailwind CSS** (custom theme in `tailwind.config.js`)
- **Framer Motion** (for animations)
- **Vite** (blazing fast dev server)

To modify styles:
1. Edit `frontend/tailwind.config.js` for colors/fonts
2. Edit `frontend/src/styles/globals.css` for custom CSS
3. Edit components in `frontend/src/App.tsx`

---

## 📊 Add More Features

### Want to add playoff simulations?
```python
# backend/app/models/playoff_sim.py
from typing import List
import random

def simulate_cfp_bracket(teams: List[str], ratings: dict) -> dict:
    # Your Monte Carlo simulation here
    pass
```

### Want real-time updates?
```python
# backend/main.py
from fastapi_utils.tasks import repeat_every

@app.on_event("startup")
@repeat_every(seconds=3600)  # Every hour
async def update_data():
    cfbd.fetch_all_divisions(2025)
    # Update rankings
```

### Want user accounts?
Add FastAPI Users or Auth0 integration

---

## 🐛 Troubleshooting

### "Module not found" errors
```bash
cd backend
pip install -r requirements.txt
```

### Port already in use
```bash
# Change ports in docker-compose.yml
# Or kill existing processes:
lsof -ti:8000 | xargs kill
lsof -ti:3000 | xargs kill
```

### Frontend won't compile
```bash
cd frontend
rm -rf node_modules
npm install
```

---

## 🚢 Deploy When Ready

### Vercel (Frontend - FREE)
```bash
cd frontend
npm run build
vercel deploy
```

### Railway (Backend - $5/month)
```bash
railway login
railway init
railway up
```

Total cost: ~$14-16/month (with Anthropic API)

---

## 📚 Resources

- **CFBD Docs**: https://collegefootballdata.com/
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **React Docs**: https://react.dev/
- **Tailwind Docs**: https://tailwindcss.com/

---

## 💡 Ideas to Implement

- [ ] Team comparison tool
- [ ] Playoff probability tracker
- [ ] Historical trend charts
- [ ] Social media sharing
- [ ] Email alerts for upsets
- [ ] Mobile app version
- [ ] Live game tracking
- [ ] Betting line comparisons
- [ ] Conference strength analysis
- [ ] Player statistics integration

---

**Have fun building! The foundation is solid - now make it yours! 🏈**
