<p align="center">
  <h1 align="center">🧠 Intelli-Credit</h1>
  <p align="center"><strong>AI-Powered Corporate Credit Appraisal Engine</strong></p>
  <p align="center">
    <em>18 autonomous AI agents • LangGraph orchestration • XGBoost+LightGBM scoring • Adversarial decision committee</em>
  </p>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" />
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white" />
  <img alt="React" src="https://img.shields.io/badge/React-18-61DAFB?style=flat-square&logo=react&logoColor=black" />
  <img alt="LangGraph" src="https://img.shields.io/badge/LangGraph-Orchestration-FF6B35?style=flat-square" />
  <img alt="License" src="https://img.shields.io/badge/License-MIT-green?style=flat-square" />
</p>

---

## 📋 Overview

Intelli-Credit replaces weeks of manual corporate credit underwriting with a **20-node LangGraph pipeline** that orchestrates **18 specialized AI agents** across five cognitive layers — modeled on a traditional credit committee.

The system ingests financial documents, evaluates the borrower across the Five Cs of Credit, runs adversarial research, performs forensic analysis, scores via an ML ensemble, stages a courtroom-style debate, audits for bias, and auto-generates a professional **Credit Appraisal Memo (CAM)** — all in minutes.

---

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| **Five Cs Assessment** | 5 agents scoring Character, Capacity, Capital, Collateral & Conditions (0–100) |
| **Research Swarm** | Optimist, Pessimist & Fact-Checker agents — self-correcting adversarial intelligence |
| **Specialist Layer** | ESG, AML/KYC, Forensic Accounting, Sector Stress, Entity Graph Builder, Primary Insight |
| **ML Scoring Engine** | XGBoost + LightGBM stacking ensemble with SHAP explainability (22 features) |
| **Decision Committee** | Prosecutor → Defense → Judge → Constitutional Auditor (courtroom-style debate) |
| **CAM Generator** | Auto-generated Credit Appraisal Memo in DOCX & PDF with corporate formatting |
| **Real-Time Dashboard** | WebSocket-powered live agent timeline, radar charts, and stress testing |
| **Bias Auditing** | Constitutional Auditor checks every verdict for cognitive bias and regulatory compliance |

---

## 🏗️ Architecture

```
Document Upload → Ingestion → Five Cs → Research Swarm → Specialist Intelligence
  → ML Scoring → Decision Committee → Constitutional Audit → CAM → Verdict
```

**Pipeline:** 20-node directed acyclic graph built with LangGraph `StateGraph`. Each node receives and enriches a shared `CreditState` (60+ fields) as it flows through the pipeline.

<details>
<summary><strong>Full Pipeline Flow</strong></summary>

```
ingest
 └→ character → capacity → capital → collateral → conditions       [Layer 1: Five Cs]
     └→ optimist → pessimist → factchecker                         [Layer 2: Research]
         └→ esg → aml_kyc → forensic → sector_stress               [Layer 3: Specialists]
             └→ entity_graph → primary_insight
                 └→ scoring                                         [Layer 4: ML Scoring]
                     └→ prosecution → defense → judge               [Layer 4: Decision]
                         └→ constitutional_audit → generate_cam     [Layer 5: Oversight]
                             └→ END
```

</details>

---

## 🛠️ Tech Stack

### Backend
| Tool | Purpose |
|------|---------|
| Python 3.11+ | Core runtime |
| FastAPI | REST API + WebSocket server |
| LangGraph | Multi-agent orchestration (StateGraph DAG) |
| Pydantic v2 | Schema validation |
| pdfplumber | PDF parsing |
| python-docx / fpdf2 | CAM document generation |

### Machine Learning
| Tool | Purpose |
|------|---------|
| XGBoost + LightGBM | Gradient boosted trees (stacking ensemble) |
| Scikit-learn | Meta-classifier, preprocessing |
| SHAP | Feature attribution & explainability |

### LLM Engine (Multi-Model Fallback)
| Provider | Model |
|----------|-------|
| Mistral AI | Mistral Large |
| Groq | Llama 3 70B |
| Google | Gemini 2.0 Flash |

### Frontend
| Tool | Purpose |
|------|---------|
| React 18 + Vite 5 | UI framework & dev server |
| Tailwind CSS 3 | Utility-first styling |
| Framer Motion | Animations & transitions |
| Recharts | Five Cs radar chart |
| Cytoscape.js | Entity knowledge graph |
| Lucide React | Icon system |

---

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- Node.js 18+
- API keys for at least one LLM provider (Mistral, Groq, or Gemini)

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd muncipal

# Backend
cd backend
pip install -r requirements.txt

# (Optional) Train ML models
python -m backend.scoring.train_model

# Start the API server
uvicorn api.main:app --reload
```

```bash
# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

### Environment Variables

Create a `.env` file in the project root:

```env
MISTRAL_API_KEY=your_mistral_key
GROQ_API_KEY=your_groq_key
GOOGLE_API_KEY=your_gemini_key
```

### Usage

1. Open **http://localhost:5173**
2. Use the **Demo Scenarios** on the Dashboard for quick testing
3. Or upload your own PDF financial documents
4. Watch the 18-agent pipeline execute in real-time
5. Download the auto-generated CAM (DOCX / PDF)

---

## 📁 Project Structure

```
muncipal/
├── backend/
│   ├── agents/
│   │   ├── five_cs/          # Character, Capacity, Capital, Collateral, Conditions
│   │   ├── research/         # Optimist, Pessimist, Fact-Checker
│   │   ├── specialist/       # ESG, AML, Forensic, Sector Stress, Entity Graph
│   │   ├── decision/         # Prosecutor, Defense, Judge, Constitutional Auditor
│   │   ├── base_agent.py     # Abstract base class for all agents
│   │   └── orchestrator.py   # 20-node LangGraph pipeline
│   ├── api/                  # FastAPI routes, WebSocket manager
│   ├── cam/                  # CAM generator (DOCX + PDF)
│   ├── core/                 # Config, schemas, LLM client, knowledge graph
│   ├── ingestor/             # PDF, ITR, GST, bank statement parsers
│   ├── research/             # eCourts, MCA, news, RBI scrapers
│   ├── scoring/              # XGBoost+LightGBM engine, stress test, risk premium
│   └── tests/                # Unit and integration tests
├── frontend/
│   └── src/
│       ├── pages/            # Landing, Dashboard, Analysis, About
│       └── components/       # AgentTimeline, FiveCsRadar, StressTestPanel, etc.
├── docker-compose.yml
├── info.md                   # Detailed project presentation document
└── README.md
```

---

## 📄 Documentation

For a comprehensive breakdown of the prototype — including architecture diagrams, scoring methodology, agent descriptions, scalability analysis, and real-world applications — see **[info.md](./info.md)**.

---

## 📝 License

This project is licensed under the MIT License.

---

<p align="center">
  <strong>Intelli-Credit</strong> — Where AI meets banking intelligence.
</p>
