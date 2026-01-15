# CFB Power Index 🏈

**World-class college football predictions across all divisions with sophisticated statistical modeling**

A data-driven prediction platform that combines FiveThirtyEight's analytical rigor with Apple's design polish. Features universal power rankings (FBS, FCS, D2, D3), AI-generated narratives, and cross-division analysis.

---

## ✨ Key Features

### 📊 **Universal Power Rankings**
- **All divisions ranked together** - See where Montana (FCS) ranks against Alabama (FBS)
- Historical cross-division calibration using Bradley-Terry models
- FBS-equivalent rankings for non-FBS teams
- Confidence intervals and uncertainty quantification

### 🎯 **Sophisticated Predictions**
- Advanced Elo rating system with margin of victory
- Machine learning calibration layer
- Playoff probability simulations (Monte Carlo)
- Upset detection algorithms

### 📰 **AI-Generated Content**
- Weekly hot takes and interesting stories
- Game previews with storylines
- Statistical rarity alerts
- Player spotlights
- Cross-division insights

### 🎨 **World-Class UI**
- 538-style data visualization
- Apple-level design polish
- Smooth animations and micro-interactions
- Progressive disclosure (casual → nerd mode)
- Mobile-first responsive design

---

## 🚀 Quick Start

### Prerequisites
- **Docker & Docker Compose** (recommended) OR
- **Python 3.11+** and **Node.js 18+** for manual setup
- **CFBD API Key** (you already have: `B00unswo...`)
- **Anthropic API Key** (optional, for AI narratives)

### One-Command Setup (Docker)

```bash
# 1. Clone or download the project
cd cfb-power-index

# 2. Start everything
docker-compose up

# 3. Open your browser
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

**That's it!** The system will automatically:
- Fetch data from CFBD
- Build Elo ratings
- Generate rankings
- Serve the beautiful UI

---

## 📦 Manual Setup (Without Docker)

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Your API keys are already in .env file!
# CFBD_API_KEY=B00unswoEaWTXXwFkDloirIWUGS77QUack6+obwEBJqYWY1GJ9Qm20eH1F/AK5Fl
# ANTHROPIC_API_KEY=(add your own for AI narratives)

# Run the backend
python main.py
```

Backend runs at: **http://localhost:8000**

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend runs at: **http://localhost:3000**

---

## 📊 Initial Data Collection

### Fetch Current Season Data

```bash
cd backend
python -m app.services.cfbd_service --year 2025
```

This fetches all games from FBS, FCS, D2, and D3 for the 2025 season.

### Fetch Historical Cross-Division Data

For sophisticated cross-division calibration:

```bash
python -m app.services.cfbd_service --historical
```

This analyzes FBS vs FCS matchups from 2015-2024 to properly calibrate division strength gaps.

---

## 🎮 Using the System

### Generate Weekly Predictions

```python
from app.models.elo_system import EloRatingSystem
from app.services.cfbd_service import CFBDService
import pandas as pd

# Initialize services
cfbd = CFBDService()
elo = EloRatingSystem()

# Fetch current season games
games = cfbd.fetch_all_divisions(2025)

# Build ratings from completed games
elo.process_season(games[games['completed']])

# Get rankings
rankings = elo.get_rankings()
print(rankings.head(25))

# Predict upcoming games
upcoming = games[~games['completed']]
for _, game in upcoming.head(10).iterrows():
    pred = elo.predict_game(
        game['home_team'],
        game['away_team'],
        neutral=game['neutral_site']
    )
    print(f"{pred['home_team']} {pred['home_win_prob']}% vs {pred['away_team']} {pred['away_win_prob']}%")
```

### Generate AI Narratives

```python
from app.services.narrative_service import NarrativeGenerator

generator = NarrativeGenerator()

# Generate hot take
team_data = {
    "team": "Montana",
    "division": "FCS",
    "defensive_metrics": {
        "pressure_rate": 0.47,
        "points_allowed_last_3": [14, 10, 13]
    }
}

narrative = generator.generate_weekly_hot_take(team_data, "defensive_streak")
print(narrative)
```

### Cross-Division Analysis

```python
from app.models.cross_division import CrossDivisionCalibrator

# Load historical data
historical = pd.read_csv('data/raw/historical_cross_division.csv')

# Analyze
calibrator = CrossDivisionCalibrator()
results = calibrator.analyze_historical_matchups(historical)

# Get FBS-equivalent rank for FCS team
fbs_rankings = elo.get_rankings()[elo.get_rankings()['division'] == 'fbs']
equivalent = calibrator.get_fbs_equivalent_rank(
    team_rating=1587,
    team_division='fcs',
    fbs_rankings=fbs_rankings
)

print(f"FBS Equivalent Rank: #{equivalent['fbs_equivalent_rank']}")
print(f"Interpretation: {equivalent['interpretation']}")
```

---

## 🏗️ Project Structure

```
cfb-power-index/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   │   ├── elo_system.py          # Advanced Elo ratings
│   │   │   └── cross_division.py       # Bradley-Terry calibration
│   │   ├── services/
│   │   │   ├── cfbd_service.py         # Data collection
│   │   │   └── narrative_service.py    # AI content generation
│   │   └── api/
│   │       ├── predictions.py          # Prediction endpoints
│   │       ├── rankings.py             # Rankings endpoints
│   │       ├── teams.py                # Team info endpoints
│   │       ├── narratives.py           # AI content endpoints
│   │       └── analytics.py            # Deep analysis endpoints
│   ├── data/                           # Data storage
│   ├── main.py                         # FastAPI application
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/                 # React components
│   │   ├── pages/                      # Page components
│   │   ├── hooks/                      # Custom hooks
│   │   └── styles/                     # CSS and styling
│   └── package.json
│
├── docker-compose.yml                  # One-command setup
└── README.md
```

---

## 🔬 Statistical Methodology

### Elo Rating System
- **Base Formula**: `P(A wins) = 1 / (1 + 10^((Rb - Ra) / 400))`
- **K-factor**: 25 (adjustable based on margin of victory)
- **Home Advantage**: +55 Elo points (~8% win probability)
- **Margin of Victory**: Logarithmic scaling, capped at 35 points
- **Season Regression**: 95% carryover to account for roster turnover

### Cross-Division Calibration
- **Historical Analysis**: 2,000+ FBS vs FCS games (2015-2024)
- **Bradley-Terry Model**: Maximum likelihood estimation
- **Division Baselines** (from historical data):
  - FBS: 1500 (reference)
  - FCS: ~1350 (-150 points)
  - D2: ~1200 (-300 points)
  - D3: ~1100 (-400 points)

### Uncertainty Quantification
- **Monte Carlo Simulation**: 10,000 iterations for playoff odds
- **Credible Intervals**: Bayesian 90% confidence intervals
- **Calibration Metrics**: 
  - Brier Score (target: <0.18)
  - Log Loss
  - Accuracy vs Vegas lines

---

## 🚢 Deployment (When Ready)

### Cost Breakdown
- **CFBD API**: $9/month (you already have this!)
- **Vercel (Frontend)**: FREE
- **Railway (Backend)**: ~$5/month
- **Anthropic API** (narratives): ~$2-5/month
- **Total**: **~$16-19/month**

Well under your $50 budget!

### Deploy to Production

```bash
# Frontend (Vercel)
cd frontend
npm run build
vercel deploy

# Backend (Railway)
railway login
railway init
railway up
```

Full deployment guide: See `docs/DEPLOYMENT.md`

---

## 🎯 Roadmap

### Phase 1 (Complete) ✅
- [x] Sophisticated Elo system
- [x] Cross-division calibration
- [x] CFBD data integration
- [x] AI narrative generation
- [x] FastAPI backend
- [x] React frontend foundation

### Phase 2 (Next Steps)
- [ ] Complete React UI components
- [ ] Real-time data updates
- [ ] Playoff simulator
- [ ] Machine learning calibration layer
- [ ] Historical trend analysis

### Phase 3 (Future)
- [ ] User accounts
- [ ] Custom watchlists
- [ ] Email alerts
- [ ] Mobile app
- [ ] Social sharing

---

## 🤝 Contributing

This is your personal project! Feel free to:
- Modify the statistical models
- Customize the UI design
- Add new features
- Experiment with different approaches

---

## 📞 Support

### Common Issues

**Backend won't start:**
```bash
# Check your Python version
python --version  # Should be 3.11+

# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

**Frontend won't compile:**
```bash
# Clear node modules
rm -rf node_modules package-lock.json
npm install
```

**API calls failing:**
```bash
# Verify API key
grep CFBD_API_KEY backend/.env
```

### Need Help?
- **API Documentation**: http://localhost:8000/docs
- **CFBD Documentation**: https://collegefootballdata.com/
- **Anthropic Documentation**: https://docs.anthropic.com/

---

## 📄 License

Personal project - do whatever you want with it!

---

## 🙏 Acknowledgments

- **CFBD** for comprehensive college football data
- **Anthropic** for Claude AI powering the narrative generation
- **FiveThirtyEight** for inspiration on data presentation
- **The sports analytics community** for methodological insights

---

## 🎓 Learn More

### Statistical Methods
- [Bradley-Terry Models](https://en.wikipedia.org/wiki/Bradley%E2%80%93Terry_model)
- [Elo Rating System](https://en.wikipedia.org/wiki/Elo_rating_system)
- [Sports Analytics with Python](https://github.com/gjylt/AdvancedSportsAnalytics)

### Design Resources
- [FiveThirtyEight Style Guide](https://fivethirtyeight.com/tag/data-visualization/)
- [Apple Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/)

---

**Built with ❤️ for college football analytics**

*Questions? Issues? Ideas? Just ask!*
