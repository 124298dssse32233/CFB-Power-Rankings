# 🚀 Real Data Setup Guide

## Quick Start with Real Backend

Your project is now configured to use **REAL DATA** from your backend by default!

### Step 1: Start the Backend

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the server
python main.py
```

Backend will run at: `http://localhost:8000`

### Step 2: Fetch Data from CFBD

```bash
# Fetch current season data
python -m app.services.cfbd_service --year 2024

# This will fetch all games from FBS, FCS, D2, D3
```

### Step 3: Build Elo Ratings

```python
# In Python console or script:
from app.models.elo_system import EloRatingSystem
from app.services.cfbd_service import CFBDService
import pandas as pd

# Initialize
elo = EloRatingSystem()
cfbd = CFBDService()

# Fetch games
games = cfbd.fetch_all_divisions(2024)

# Process completed games
completed = games[games['completed'] == True]
elo.process_season(completed)

# Get rankings
rankings = elo.get_rankings()
print(f"Processed {len(rankings)} teams")
print(rankings.head(10))
```

### Step 4: Start the Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start dev server (already configured for real data!)
npm run dev
```

Frontend will run at: `http://localhost:5173`

---

## ✅ What's Configured for Real Data

### Frontend (.env)
```bash
VITE_API_URL=http://localhost:8000
VITE_USE_MOCK_DATA=false  # Real data mode!
```

### Backend Endpoints
All 7 endpoints are implemented and ready:

1. **GET /rankings** - Power rankings with filtering
2. **GET /predictions** - Game predictions
3. **GET /teams/{team_name}** - Full team data
4. **GET /conferences/{conference_name}** - Conference standings
5. **GET /compare/{team1}/{team2}** - Head-to-head comparison
6. **GET /narratives** - AI-generated insights
7. **GET /analytics** - Deep statistical analysis

### CORS Configuration
Backend is configured to accept requests from:
- `http://localhost:5173` (Vite dev server)
- `http://localhost:3000` (Alternative)

---

## 🎯 Testing Your Setup

### 1. Test Backend API

Visit: `http://localhost:8000/docs`

You'll see interactive API documentation. Try:
- GET /rankings - Should return all teams
- GET /teams/Montana - Should return Montana's data
- GET /predictions - Should return upcoming games

### 2. Test Frontend

Visit: `http://localhost:5173`

Navigate through all pages:
- Home → Should show stats and rankings
- Rankings → Should show all teams from backend
- Predictions → Should show upcoming games
- Team pages → Click any team to see full data
- Compare → Enter two team names
- Insights → See AI narratives

---

## 🔧 Troubleshooting

### Backend Not Starting

```bash
# Check Python version (need 3.11+)
python --version

# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Check API key
grep CFBD_API_KEY backend/.env
```

### Frontend Can't Connect

```bash
# Verify backend is running
curl http://localhost:8000/health

# Check frontend .env
cat frontend/.env
# Should have VITE_USE_MOCK_DATA=false

# Restart frontend
npm run dev
```

### No Data Showing

```bash
# Make sure you've fetched and processed data
cd backend
python -m app.services.cfbd_service --year 2024

# Check if Elo system has data
python -c "from app.models.elo_system import EloRatingSystem; elo = EloRatingSystem(); print(len(elo.get_rankings()))"
```

### CORS Errors

If you see CORS errors in browser console:

1. Check backend is running on port 8000
2. Check backend/main.py has correct CORS origins
3. Restart backend after any changes

---

## 📊 Data Flow

```
CFBD API → CFBDService → Games Data
           ↓
     Elo System → Ratings
           ↓
   Backend API Endpoints
           ↓
   Frontend (via fetch)
           ↓
    Beautiful UI!
```

---

## 🎨 Customizing Data

### Change Season Year

```python
# In backend
games = cfbd.fetch_all_divisions(2023)  # Use 2023 data
```

### Filter by Division

```python
# Get only FBS teams
rankings = elo.get_rankings()
fbs_only = rankings[rankings['division'] == 'fbs']
```

### Add Custom Metrics

Edit `backend/app/models/elo_system.py` to add:
- Offensive/defensive ratings
- SOS (Strength of Schedule)
- Quality wins
- Turnover margin

---

## 🚀 Next Steps

### Enhance Backend
1. Add database persistence (SQLite/PostgreSQL)
2. Cache rankings for faster response
3. Implement real AI narratives with Claude API
4. Add playoff simulator
5. Historical trend tracking

### Improve Frontend
1. Add loading indicators
2. Error boundary components
3. Pagination for rankings
4. Team search autocomplete
5. Data refresh buttons

---

## 💾 Data Persistence

To save your Elo ratings:

```python
# Save ratings
elo = EloRatingSystem()
rankings = elo.get_rankings()
rankings.to_csv('data/rankings.csv', index=False)

# Load later
import pandas as pd
saved_rankings = pd.read_csv('data/rankings.csv')
```

---

## 🧪 Testing with Real Data

All pages should now show:
- **Real team names** from CFBD
- **Actual ratings** from Elo system
- **Real game schedules** from CFBD
- **Computed predictions** from your model

No more mock data! 🎉

---

## 📈 Performance Tips

### Backend
- Cache rankings (update every hour)
- Index database queries
- Use async endpoints for slow operations
- Pre-calculate FBS equivalents

### Frontend
- Implement data caching
- Add pagination
- Lazy load team pages
- Optimize re-renders

---

## 🎓 Understanding the Code

### Backend Structure
```
backend/
├── app/
│   ├── models/
│   │   ├── elo_system.py       # Core rating logic
│   │   └── cross_division.py   # FBS equivalents
│   ├── services/
│   │   ├── cfbd_service.py     # Data fetching
│   │   └── narrative_service.py # AI content
│   └── api/
│       ├── rankings.py          # Rankings endpoint ✅
│       ├── predictions.py       # Predictions endpoint ✅
│       ├── teams.py             # Teams endpoint ✅
│       ├── conferences.py       # Conferences endpoint ✅
│       ├── compare.py           # Compare endpoint ✅
│       └── narratives.py        # Narratives endpoint ✅
└── main.py                      # FastAPI app
```

### Frontend Structure
```
frontend/src/
├── pages/              # 7 complete pages ✅
├── lib/
│   ├── api.ts         # Real backend calls
│   └── mockData.ts    # Fallback (disabled)
└── App.tsx            # Routing
```

---

**You're all set for real data! 🏈**

Run the commands above and your entire system will work with live college football data!
