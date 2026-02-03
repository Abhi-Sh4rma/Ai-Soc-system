# AI-Powered Security Operations Center (SOC)

A realistic SOC platform that correlates alerts into incidents and uses AI for severity analysis — safely and at scale.

## 🚀 Features
- Alert ingestion and management
- Manual alert-to-incident correlation
- AI-powered incident severity analysis (Ollama / Phi-3)
- Background AI execution (non-blocking)
- Database-level caching of AI results
- React frontend with SOC-style UX

## 🧠 Architecture Highlights
- **FastAPI (async)** backend
- **PostgreSQL** (Dockerized)
- **BackgroundTasks** for AI inference
- **React + Vite** frontend
- Analyst-in-the-loop AI execution
- Prevents event-loop blocking & self-DoS from LLM calls

## 🧪 SOC Workflow
1. Alerts are created
2. Alerts are correlated into an incident
3. Analyst triggers AI severity analysis
4. AI runs in background
5. Severity is cached in DB
6. UI updates without blocking

## 🛡️ Why this matters
This project focuses on **system design**, not just AI calls:
- No auto-triggered AI
- No blocking requests
- Deterministic, cache-backed behavior
- Realistic SOC decision flow

## 🛠️ Tech Stack
- FastAPI
- SQLAlchemy (Async)
- PostgreSQL (Docker)
- Ollama (Phi-3)
- React, Vite, Tailwind (optional)

## 📌 Status
Actively developed for learning SOC architecture and AI safety patterns.
