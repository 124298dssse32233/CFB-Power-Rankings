# Testing Guide 🧪

## Quick Testing with Mock Data

The frontend can run completely independently using mock data while you build out the backend!

### Enable Mock Data Mode

Create `.env` in the frontend directory:
```bash
cd frontend
echo "VITE_USE_MOCK_DATA=true" > .env
```

Now start the frontend:
```bash
npm run dev
```

Visit `http://localhost:5173` and all pages will work with realistic mock data!

## Testing Each Page

### 1. Home Page
**URL:** `/`

**What to Test:**
- Stats cards display correctly
- Hot takes section shows narratives
- Rankings preview shows top 5 teams
- "View Full Rankings" button links correctly

### 2. Rankings Page
**URL:** `/rankings`

**What to Test:**
- All 100+ teams display
- Search bar filters teams
- Division filters work (All, FBS, FCS, D2, D3)
- Trend arrows show up/down/no change
- FBS equivalent shows for non-FBS teams
- Click on team (when implemented) navigates to team page

### 3. Predictions Page
**URL:** `/predictions`

**What to Test:**
- Games display with win probabilities
- Probability bars visualize correctly
- Filter buttons work:
  - All Games
  - Upset Alerts (close games)
  - High Confidence
- Spread predictions show
- Confidence badges display

### 4. Team Page
**URL:** `/team/Montana`

**What to Test:**
- Hero section shows team info
- All 4 tabs work:
  - Overview: Chart, best wins, losses
  - Statistics: Offensive/defensive metrics
  - Schedule: Completed and upcoming games
  - History: Season narrative
- Rating chart renders
- Game cards show correctly
- Stats display properly

**Test Different Teams:**
- `/team/Montana`
- `/team/Georgia`
- `/team/South Dakota State`

### 5. Conference Page
**URL:** `/conference/Big Sky`

**What to Test:**
- Conference standings table
- Sort buttons work (rank, rating, record)
- Strength trend chart displays
- Key matchups section
- Importance indicators

### 6. Compare Page
**URL:** `/compare`

**What to Test:**
- Input both team names
- Click "Compare Teams"
- Win probability displays
- Probability bar visualizes
- Stats comparison shows
- Historical record displays (if exists)
- Stat bars show which team is better

**Try These Comparisons:**
- Montana vs Montana State
- Georgia vs Alabama
- Any two teams

### 7. Insights Page
**URL:** `/insights`

**What to Test:**
- Narratives display in grid
- Filter buttons work:
  - All Insights
  - Hot Takes
  - Game Previews
  - Team Stories
  - Stat Alerts
- Type badges show correct colors
- Date displays
- High priority indicator shows for important insights

## Testing Checklist

### Visual Tests
- [ ] Navigation bar sticks to top
- [ ] Logo links to home
- [ ] Active page highlighted in nav
- [ ] All pages are responsive (try mobile view)
- [ ] Hover effects work on cards
- [ ] Loading states show (they're fast with mock data)
- [ ] Colors and gradients look good

### Interaction Tests
- [ ] All buttons are clickable
- [ ] Links navigate correctly
- [ ] Search bars filter results
- [ ] Filter buttons toggle states
- [ ] Tabs switch content
- [ ] Forms submit properly

### Data Tests
- [ ] Rankings show 100+ teams
- [ ] Team pages show complete data
- [ ] Charts render without errors
- [ ] Stats calculate correctly
- [ ] Dates format nicely

## Browser Console

Open DevTools (F12) and check:
- No red errors in Console
- Network tab shows no failed requests (when using mock data)
- No TypeScript warnings

## Common Issues & Fixes

### "Module not found" errors
```bash
cd frontend
npm install
```

### Pages not loading
Check that `.env` has:
```
VITE_USE_MOCK_DATA=true
```

### Routing not working
Make sure you're using React Router paths:
- `/rankings` not `#rankings`
- Links use `<Link to="/path">` not `<a href>`

### Styles not applying
Check that Tailwind is working:
```bash
# Should see compiled CSS
cat frontend/src/styles/globals.css | head -20
```

## Switching to Real Backend

When your backend is ready:

1. Update `.env`:
```bash
VITE_API_URL=http://localhost:8000
VITE_USE_MOCK_DATA=false
```

2. Start backend:
```bash
cd backend
python main.py
```

3. Test API endpoints:
Visit `http://localhost:8000/docs` for interactive API testing

4. Restart frontend:
```bash
cd frontend
npm run dev
```

Now the frontend will fetch real data!

## Testing Real Backend Integration

### Manual API Tests

Use curl or browser to test endpoints:

```bash
# Rankings
curl http://localhost:8000/rankings

# Specific team
curl http://localhost:8000/teams/Montana

# Predictions
curl http://localhost:8000/predictions
```

### Check Network Tab

1. Open DevTools → Network tab
2. Navigate to a page
3. See API requests
4. Click on request to see:
   - Request URL
   - Response data
   - Status code (should be 200)

## Performance Testing

### Load Time
All pages should load in < 500ms with mock data

### Animation Smoothness
- Hover effects should be smooth
- Page transitions clean
- No janky scrolling

## Accessibility Testing

- [ ] Can navigate with keyboard (Tab key)
- [ ] Buttons have focus states
- [ ] Colors have good contrast
- [ ] Text is readable

## Mobile Testing

Test on different sizes:
- Desktop (1920px+)
- Laptop (1280px)
- Tablet (768px)
- Mobile (375px)

Use browser DevTools → Toggle Device Toolbar (Ctrl+Shift+M)

## Before Committing

Run these checks:

```bash
cd frontend

# Type check
npm run build

# Check for console errors
# Start dev server and check browser console

# Test all pages
# Go through checklist above
```

## Need Help?

Check these files for reference:
- `frontend/src/lib/mockData.ts` - Mock data structure
- `frontend/src/lib/api.ts` - API service layer
- Individual page files for component logic

---

**Happy Testing! 🎉**

The mock data system lets you develop and test the entire frontend without waiting for the backend!
