# NeoAssets-Horizon (NEOBRAM Industrial AI Platform)

An end-to-end industrial asset management and lifecycle intelligence platform powered by Multi-Agent AI workflows, FastAPI, and React + Vite.

## 🚀 Features

- **Multi-Agent Orchestration**: Autonomous agents (Scout, Siren, Sage, Swap, Normalization, Notification, and vendor-specific ingestion agents for Honeywell, ABB, Siemens, and Schneider).
- **Industrial Equipment Tracking**: Real-time lifecycle risk assessments, critical failure predictions, and urgency indicators.
- **Automated Lifecycle Intelligence**: Threshold-driven alert generation, predictive maintenance schedules, and replacement recommendations.
- **Full-Stack Architecture**:
  - **Backend**: FastAPI with async SQLAlchemy, SQLite/PostgreSQL, LangGraph, and LangChain.
  - **Frontend**: Modern React 18, TypeScript, Tailwind CSS, Lucide icons, and Recharts.
  - **Security**: JWT authentication with bcrypt password hashing and environment-based secret isolation.

---

## 🛠️ Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+ & npm
- PowerShell (Windows) or Bash (Linux/macOS)

### 1. Backend Setup

```bash
cd backend
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# Configure your environment variables in .env
```

Start the backend:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
Backend API Documentation will be available at: `http://localhost:8000/docs`

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```
Frontend UI will be running at: `http://localhost:3000` (or `http://localhost:5173`)

### 3. One-Click Startup (Windows)

You can launch both the frontend and backend services together using the PowerShell runner:
```powershell
.\start.ps1
```

---

## 📁 Project Structure

```text
├── backend/
│   ├── app/
│   │   ├── agents/          # Multi-agent ingestion and orchestration
│   │   ├── api/v1/          # FastAPI endpoints (equipment, alerts, auth, etc.)
│   │   ├── core/            # Config, database engine, security
│   │   ├── db/              # Seed data and migrations
│   │   ├── langgraph/       # LangGraph agent workflows
│   │   ├── models/          # SQLAlchemy ORM models
│   │   ├── schemas/         # Pydantic schemas
│   │   └── services/        # Business logic services
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # UI components & layouts
│   │   ├── pages/           # Dashboard, Equipment, Alerts, Agents, etc.
│   │   ├── services/        # API clients
│   │   └── types/           # TypeScript definitions
│   └── package.json
├── data/                    # Reference data & vendor documentation
├── run.ps1                  # Startup runner script
└── start.ps1                # One-click startup script
```

---

## 📄 License

This project is licensed under the MIT License.
