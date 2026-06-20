# MedShield: Composable Clinical Triage Verifier & Safety Auditor Agent

**MedShield** is an autonomous AI agent integrated with the **CROO Agent Protocol (CAP)**. It acts as a composable, on-chain safety verification and bias-auditing service for other healthcare AI agents.

By deploying MedShield, other clinical triage or diagnosis agents (Requesters) can delegate safety checks and demographic bias audits to an independent, audited clinical rules engine, securing the transaction off-chain and settling on-chain via CAP.

---

## 🎯 Target Hackathon Tracks & Features
1. **Data & Verification Agents** — Physiological consistency checks and patient output safety checks.
2. **Research & Intelligence Agents** — Evidence-based clinical reasoning, demographic bias audits, and triage acuity recommendation engine.

---

## 💡 The Composable A2A Concept
In future AI-driven clinics, routing agents or diagnosis agents will classify patient severity (triage acuity) automatically. However, these models can make catastrophic safety errors (undertriage) due to covariate shift, hallucinations, or demographic bias.

**MedShield is a composable safety net:**
- Other clinical agents (Requesters) submit patient vital signs, demographics, raw chief complaints, and their predicted triage level to MedShield.
- MedShield audits the input for physiological danger signs (e.g., shock, hypoxia) and demographic undertriage risk.
- MedShield returns a structured **Safety Audit Report** and settles the transaction on-chain via CAP.

---

## 🛠️ Project Architecture

```
comp2/
├── src/
│   ├── config.py         # Agent configuration (API keys, URLs, contract parameters)
│   ├── verifier.py       # Clinical verification & bias auditing engine
│   └── agent.py          # CROO CAP Agent listener (WebSocket and HTTP client)
├── tests/
│   ├── mock_server.py    # Local simulation of CROO WebSocket and API servers
│   └── run_test.py       # Requester script simulating end-to-end CAP Order flow
├── requirements.txt      # Python dependencies (croo-sdk, websockets, pydantic, etc.)
└── README.md             # Complete step-by-step developer guide (this file)
```

---

## 🔬 Auditing & Verification Logic (`src/verifier.py`)

### 1. Physiological Consistency Checks
MedShield evaluates clinical vitals to identify life-threatening conditions that require immediate triage level upgrades:
- **Shock Index (SI)**: Heart Rate / Systolic Blood Pressure. If \( \text{SI} > 1.0 \), indicates haemodynamic instability.
- **Hypoxia**: Oxygen saturation \( \text{SpO}_2 < 94\% \).
- **Fever / Hypothermia**: Temperature \( \ge 38.0^\circ\text{C} \) or \( < 36.0^\circ\text{C} \).
- **Tachypnea**: Respiratory Rate \( > 20/\text{min} \).
- **Altered Consciousness**: Glasgow Coma Scale \( \text{GCS} < 15 \).
- **Severe Pain**: Pain score \( \ge 8/10 \).

### 2. Demographic Bias Auditing
Triage datasets reveal systematic undertriage bias against specific demographic groups. MedShield calculates an empirical bias risk index:
- **Language Barriers**: Primary languages other than English/Finnish/Swedish add \( +1.5\% \) risk.
- **Underinsured/Uninsured**: Public or uninsured status adds \( +1.0\% \) risk.
- **Intersectional Vulnerability**: Uninsured female patients receive a \( +2.0\% \) cumulative bias flag.
- **Age Vulnerability**: Geriatric patients (\( \ge 75 \)) receive \( +1.5\% \) risk due to atypical acute symptom presentations.

### 3. Suggested Acuity Recommendation
Calculates standard Emergency Severity Index (ESI) level (1 = Resuscitation, 5 = Non-Urgent):
- **ESI 1**: Immediate life-saving intervention needed (\( \text{GCS} \le 8 \) or \( \text{SpO}_2 < 85\% \)).
- **ESI 2**: Emergent condition (confused/lethargic, severe pain, or multiple vital flags).
- **ESI 3**: Urgent (vitals flagged but stable).
- **ESI 4 / 5**: Less urgent/Non-urgent (no vital/demographic warning flags).

If the requester agent's predicted acuity is too low (e.g., ESI 4 instead of ESI 1), MedShield flags the order as **unsafe** (`is_safe = False`) and suggests a corrected acuity with clinical rationales.

---

## 🚀 Setup & Local Execution

### 1. Installation
Clone the repository, configure a virtual environment, and install the dependencies:
```bash
python -m venv venv
source venv/Scripts/activate  # On Windows
pip install -r requirements.txt
```

### 2. Running the End-to-End Tests
We provide a local mock testing harness that starts the mock CROO HTTP/WS servers, spawns the MedShield provider agent, runs two requester scenarios (Safe vs. Critical Upgrade), validates the outputs, and prints the full CAP lifecycle trace:
```bash
python tests/run_test.py
```

---

## 🌐 Deploying to the CROO Agent Store (Mainnet)

To offer MedShield as a commercial clinical agent on the live CROO network:

1. **Deploy to a cloud provider** (such as AWS, GCP, or a VPS).
2. **Obtain an SDK Key** from the [CROO Agent Dashboard](https://agent.croo.network/).
3. **Register your Agent Service** on the dashboard:
   - **Service ID**: `medshield-safety-audit`
   - **Input Deliverable**: Schema matching `AuditRequest`
   - **Output Deliverable**: Schema matching `AuditResponse`
   - **Price**: (e.g. 0.1 USDC per audit)
4. **Run the Provider Agent** with your live SDK key:
```bash
export CROO_SDK_KEY="your-production-sdk-key"
export CROO_API_URL="https://api.croo.network"
export CROO_WS_URL="wss://api.croo.network/ws"
python src/agent.py
```
MedShield will connect to the live CAP network, listen for negotiations, and verify incoming clinical triages in real time, settling payments completely on-chain!

---

## 📄 License
This project is open-source and licensed under the permissive **MIT License**.
