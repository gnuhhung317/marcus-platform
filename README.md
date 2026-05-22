# 🛡️ Marcus Trading: Distributed Signal & Execution Ecosystem

Marcus is a comprehensive ecosystem for automated trading, designed to bridge the gap between complex quantitative analysis (Alpha generation) and reliable, real-time execution.

## 🌌 System Architecture

The ecosystem is built on the principle of **Clean Boundaries**, separating analysis from execution to ensure stability and security.

### 🧠 1. Signal Source (The Brain)
- **Projects**: `bot-framework-python`, `sample_bot`
- **Responsibility**: Alpha-seeking and signal generation using technical analysis and Machine Learning (Meta-Labeling).
- **Output**: Standardized "Execution Intents".

### 🛡️ 2. Signal Core Backend (The Guard)
- **Project**: `signal-core-backend`
- **Responsibility**: Central hub for signal ingestion, user subscription management, and real-time distribution. It applies global risk management and translates strategy logic into execution instructions.
- **Tech**: Spring Boot, Kafka, Redis, PostgreSQL.

### 🕹️ 3. Frontend & Marketplace (The Interface)
- **Project**: `marcus-nextjs`
- **Responsibility**: User dashboard for monitoring performance, managing subscriptions, and discovering new bots.
- **Tech**: Next.js (TypeScript), Tailwind CSS.

### 🦾 4. Local Executor (The Arms)
- **Project**: `local-executor-client`
- **Responsibility**: Blind execution of signals on the user's exchange account. It maintains order lifecycle state and reports back execution events to the core.
- **Tech**: Python, CCXT, SQLite.

---

## 📂 Documentation Map

- **[System Overview](docs/architecture/SYSTEM_OVERVIEW.md)**: Design philosophy, multi-timeframe strategy, and data schemas.
- **[Vision & Roadmap](docs/product/VISION_AND_PLAN.md)**: Project goals, problem statement, and development phases.
- **[UI/UX Research Guide](docs/design/UI_UX_RESEARCH_GUIDE.md)**: Methodology for designing the platform interface.
- **[Backend Technical Docs](signal-core-backend/README.md)**: Detailed Spring Boot architecture and flows.

---

## 🚀 Getting Started

1.  **Backend**: Follow the [Backend README](signal-core-backend/README.md) to set up the Spring Boot service.
2.  **Frontend**: Navigate to `marcus-nextjs` and run `npm install && npm run dev`.
3.  **Bot Development**: Use the `bot-framework-python` to start building your own strategies.
4.  **Execution**: Set up the `local-executor-client` with your exchange API keys.

---

## 📜 License
Internal Project - All Rights Reserved.
