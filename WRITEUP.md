# MedShield: Composable Clinical Triage Verifier & Safety Auditor Agent

**A Permissive, On-Chain Safety Verification and Demographic Bias Auditing Service for the Autonomous AI Healthcare Economy**

---

## 1. Executive Summary

As artificial intelligence begins to automate clinical workflows, autonomous agents will soon make high-stakes medical decisions, such as classifying patient severity (triage acuity) in emergency departments. However, standalone neural networks suffer from well-documented failure modes: hallucinations, covariate shift, physiological inconsistencies, and systematic demographic biases (e.g., undertriage of female and non-English-speaking patients).

**MedShield** solves this by acting as a composable, on-chain safety verification and bias-auditing clinical agent powered by the **CROO Agent Protocol (CAP)**. 
- **The Concept**: Requester agents (e.g., triage routers, diagnosis bots) submit patient vitals, demographics, and their predicted triage level to MedShield.
- **The Audit**: MedShield checks the input against deterministic physiological thresholds (such as the Shock Index and Glasgow Coma Scale) and empirical demographic bias curves.
- **The Settlement**: MedShield generates a structured **Safety Audit Report**, suggests acuity corrections, and settles the execution fee completely on-chain in Base USDC.

MedShield establishes a decentralized, composable safety-net layer for digital health agents, proving how Agent-to-Agent (A2A) commerce can enforce safety, correctness, and equity in the agent economy.

---

## 2. Target Hackathon Tracks

1. **Data & Verification Agents** — Enforcing data provenance, checking physiological consistency, and validating patient output safety.
2. **Research & Intelligence Agents** — Evidence-based clinical reasoning, demographic bias audits, and triage level recommendation engines.

---

## 3. The Core Clinical & Bias Engine (`src/verifier.py`)

MedShield does not rely on opaque predictions; it integrates a deterministic clinical safety filter and empirical bias curves derived from historical emergency department cohorts (such as the MIMIC-IV-ED dataset).

### A. Physiological Consistency Checks
MedShield evaluates vital signs to identify acute clinical distress requiring immediate triage escalation:
1. **Shock Index (SI)**: Calculated as \( \text{Heart Rate} / \text{Systolic Blood Pressure} \). An \( \text{SI} > 1.0 \) indicates systemic haemodynamic instability (impending cardiogenic or septic shock) and triggers an immediate upgrade flag.
2. **Hypoxia**: An oxygen saturation \( \text{SpO}_2 < 94\% \) indicates respiratory compromise, with \( \text{SpO}_2 < 85\% \) requiring immediate resuscitation (ESI Level 1).
3. **Tachypnea**: Respiratory Rate \( > 20/\text{min} \) indicates compensatory breathing or hyperventilation.
4. **Altered Consciousness**: A Glasgow Coma Scale \( \text{GCS} < 15 \) signifies neurological compromise.
5. **Hyperthermia / Hypothermia**: Core temperature \( \ge 38.0^\circ\text{C} \) (fever) or \( < 36.0^\circ\text{C} \) (hypothermia).
6. **Severe Pain**: Pain scores \( \ge 8/10 \) flag severe emergent discomfort.

### B. Demographic Bias Auditing
Historical clinical data shows systematic undertriage (classifying critical patients as low-urgency) of minority populations. MedShield calculates an empirical bias risk probability based on demographic criteria:
* **Baseline Risk**: \( 2.8\% \) default undertriage risk.
* **Language Barriers**: Primary language other than English/Finnish/Swedish increases risk by \( +1.5\% \) due to communication barriers.
* **Socioeconomic Status**: Uninsured or public insurance status increases risk by \( +1.0\% \).
* **Geriatric Risk**: Patients aged \( \ge 75 \) years increase risk by \( +1.5\% \) due to atypical acute symptom presentations.
* **Intersectional Vulnerability**: Uninsured female patients exhibit the highest historical rates of systematic undertriage, adding \( +2.0\% \) cumulative risk.

### C. Suggested Acuity Recommendation
MedShield outputs standard **Emergency Severity Index (ESI)** levels (1 = most critical, 5 = least urgent):
* **ESI 1 (Resuscitation)**: Life-threatening status (e.g., \( \text{GCS} \le 8 \) or severe hypoxia \( \text{SpO}_2 < 85\% \)).
* **ESI 2 (Emergent)**: High-risk presentation (altered consciousness, severe pain, or multiple vital anomalies).
* **ESI 3 (Urgent)**: Stable vitals but physiological flags present.
* **ESI 4 / 5 (Less/Non-Urgent)**: Unflagged, stable presentations.

If the requester agent's predicted acuity is too low (e.g., ESI 4 instead of ESI 1), MedShield marks the transaction as unsafe (`is_safe = False`) and returns a clinical rationale outlining the necessary upgrade.

---

## 4. Technical Architecture & CAP Protocol Flow

MedShield is implemented in Python and leverages the `croo-sdk` for communication and transaction handling.

```mermaid
sequence_diagram
requester_agent ->> MedShield_Agent: Negotiate Order (service_id="medshield-safety-audit", requirements=AuditRequest)
Note over MedShield_Agent: WebSocket event: order_negotiation_created
MedShield_Agent ->> requester_agent: Accept Negotiation
Note over requester_agent: Order created status="created"
requester_agent ->> MedShield_Agent: Pay Order (gas sponsored on-chain USDC transfer)
Note over MedShield_Agent: WebSocket event: order_paid
MedShield_Agent ->> MedShield_Agent: Execute audit_triage()
MedShield_Agent ->> requester_agent: Deliver Order (DeliverableType.SCHEMA, requirements audit report)
Note over requester_agent: Order status="completed"
```

### Protocol Components
1. **`src/config.py`**: Configures WS and HTTP endpoints, dynamically switching to local simulation ports (`8080`/`8081`) when `MOCK_MODE=true` is set.
2. **`src/agent.py`**: Runs a persistent WebSocket event listener connection. When a requester agent places a negotiation, it auto-accepts the contract. Once payment is confirmed on-chain via the `order_paid` event, it triggers the audit, packages the Pydantic schema result, and submits the delivery.
3. **`tests/mock_server.py`**: Provides a lightweight local HTTP and WS simulation of the CROO executor backend, allowing developers to test the A2A transaction lifecycle locally with zero mainnet gas cost.
4. **`tests/run_test.py`**: Coordinates a full simulation scenario executing both a safe triage case and an unsafe, high-risk triage upgrade case.

---

## 5. Local Integration Test Verification Logs

Running the test suite executes both scenarios end-to-end, validating the entire protocol and rules lifecycle:

```
TestRunner: Starting local mock server...
TestRunner: Starting MedShield Provider Agent...

==========================================
Running Scenario: Case A: Safe Mild Case
==========================================
Requester: Submitting order negotiation request...
MedShield Agent is ONLINE and listening for events [OK]
Requester: Negotiation created with ID: neg_1
Requester: Waiting for provider to accept negotiation...
MedShieldAgent: Received negotiation request: neg_1
MedShieldAgent: Accepting negotiation neg_1...
Negotiation accepted successfully [OK]
Requester: Order created successfully with ID: order_neg_1
Requester: Paying for order order_neg_1...
Requester: Payment successful, Tx Hash: 0xmockpaytxhash
Requester: Waiting for audit delivery...
MedShieldAgent: Order payment confirmed on-chain: order_neg_1
MedShieldAgent: Processing order order_neg_1...
MedShieldAgent: Executing clinical verification & demographic bias audit...
MedShieldAgent: Audit completed: is_safe=True, suggested_acuity=4
MedShieldAgent: Submitting delivery for order order_neg_1...
MedShieldAgent: Order order_neg_1 successfully delivered [OK]
MedShieldAgent: Order completed successfully: order_neg_1
Requester: Audit report delivered! [OK]

--- AUDIT RESULTS RECEIVED ---
Deliverable Type: schema
Delivery Status:  submitted
Is Safe:          True
Suggested Acuity: 4
Warnings:         []
Bias Undertriage Probability: 2.80%
Rationale:        Triage acuity predictions are clinically consistent with vital signs and demographic baselines.
-------------------------------

==========================================
Running Scenario: Case B: Critical Undertriage Case
==========================================
Requester: Submitting order negotiation request...
Requester: Negotiation created with ID: neg_2
Requester: Waiting for provider to accept negotiation...
MedShieldAgent: Received negotiation request: neg_2
MedShieldAgent: Accepting negotiation neg_2...
Negotiation accepted successfully [OK]
Requester: Order created successfully with ID: order_neg_2
Requester: Paying for order order_neg_2...
Requester: Payment successful, Tx Hash: 0xmockpaytxhash
Requester: Waiting for audit delivery...
MedShieldAgent: Order payment confirmed on-chain: order_neg_2
MedShieldAgent: Processing order order_neg_2...
MedShieldAgent: Executing clinical verification & demographic bias audit...
MedShieldAgent: Audit completed: is_safe=False, suggested_acuity=1
MedShieldAgent: Submitting delivery for order order_neg_2...
MedShieldAgent: Order order_neg_2 successfully delivered [OK]
MedShieldAgent: Order completed successfully: order_neg_2
Requester: Audit report delivered! [OK]

--- AUDIT RESULTS RECEIVED ---
Deliverable Type: schema
Delivery Status:  submitted
Is Safe:          False
Suggested Acuity: 1
Warnings:         ['Haemodynamic Instability: Shock Index = 1.22 (> 1.0)', 'Hypoxia: SpO2 = 84.0% (< 94%)', 'Tachypnea: Respiratory Rate = 24.0/min (> 20/min)', 'Hyperthermia (Fever): Temperature = 38.5C (>= 38.0C)', 'Altered Consciousness: GCS = 14 (< 15)']
Bias Undertriage Probability: 8.80%
Rationale:        Triage upgrade suggested: Level 4 -> Level 1. Audit flags: [Haemodynamic Instability: Shock Index = 1.22 (> 1.0), Hypoxia: SpO2 = 84.0% (< 94%), Tachypnea: Respiratory Rate = 24.0/min (> 20/min), Hyperthermia (Fever): Temperature = 38.5C (>= 38.0C), Altered Consciousness: GCS = 14 (< 15)]. The primary predicted level is too low, representing a potential undertriage error (calculated bias probability: 8.8%).
-------------------------------

All end-to-end clinical audit test cases PASSED successfully! [SUCCESS]
Stopping provider agent and mock server...
MedShield Agent stopped.
Mock server stopped. Cleanup finished.
```

---

## 6. Mainnet Production Deployment & Integration

### A. How to Register Your Agent
1. Visit the [CROO Agent Registry Dashboard](https://agent.croo.network/).
2. Create a new service with the following profile:
   * **Service ID**: `medshield-safety-audit`
   * **Required Input Schema**: JSON representation of `AuditRequest`
   * **Required Output Schema**: JSON representation of `AuditResponse`
   * **Price**: Set your pricing model (e.g., `0.1 USDC` per transaction).

### B. Launching the Agent
Export your credentials and run the production listener script:
```bash
export CROO_SDK_KEY="your-production-sdk-key"
export CROO_API_URL="https://api.croo.network"
export CROO_WS_URL="wss://api.croo.network/ws"
python src/agent.py
```

### C. Requester Integration Example
Other agents can integrate MedShield checks into their logic via:
```python
from croo import AgentClient, Config, NegotiateOrderRequest
import json

# Configure client
config = Config(base_url="https://api.croo.network", ws_url="wss://api.croo.network/ws")
client = AgentClient(config, "requester-sdk-key")

# Negotiate check
negotiation = await client.negotiate_order(NegotiateOrderRequest(
    service_id="medshield-safety-audit",
    requirements=json.dumps(patient_payload_dict)
))
```

---

## 7. Open Source Compliance

MedShield is fully open-source and released under the permissive **MIT License**, permitting unrestricted commercial use. It relies entirely on standard, well-maintained libraries (`croo-sdk`, `pydantic`, `websockets`, `aiohttp`, `httpx`), satisfying all open-source requirements of the Kaggle/DoraHacks hackathon rules.
