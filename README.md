Real Estate Analysis Chatbot

Tech Stack
- Backend: Django (Python), openpyxl, requests
- Frontend: React (Vite), Chart.js, Bootstrap

Features
- Paste or upload text dataset and query by locality
- Returns a summary, trend chart, and filtered rows
- Supports: single area analysis, area comparison, price growth over N years

Local Setup
1) Backend
   - python -m venv .venv
   - .\\.venv\\Scripts\\pip install -r backend/requirements.txt
   - .\\.venv\\Scripts\\python backend/manage.py migrate
   - .\\.venv\\Scripts\\python backend/manage.py runserver 8000
   - Health: http://127.0.0.1:8000/api/health

2) Frontend
   - cd frontend
   - npm install
   - npm run dev
   - App: http://localhost:5173/

Usage
- Upload: paste dataset text in the Upload card, click Upload
- Query examples:
  - Analyze Wakad
  - Compare Ambegaon Budruk and Aundh demand trends
  - Show price growth for Akurdi over the last 3 years

Deployment
- Deploy backend on Render/Heroku (WSGI)
- Deploy frontend on Vercel/Netlify (static build)

Notes
- CORS enabled for local dev
- Google Sheet auto-download is cached; paste upload overrides in-memory data
