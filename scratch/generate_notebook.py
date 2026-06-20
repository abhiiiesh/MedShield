import json
import os
import sys

# Ensure script runs from project root context
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

def read_file(relative_path):
    path = os.path.join(root_dir, relative_path)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def main():
    print("Reading project source files...")
    config_code = read_file("src/config.py")
    verifier_code = read_file("src/verifier.py")
    agent_code = read_file("src/agent.py")
    mock_server_code = read_file("tests/mock_server.py")
    run_test_code = read_file("tests/run_test.py")
    requirements_txt = read_file("requirements.txt")

    print("Structuring notebook cells...")
    cells = [
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "# MedShield: Composable Clinical Triage Verifier & Safety Auditor Agent\n\n",
                "**MedShield** is an autonomous clinical agent built on the **CROO Agent Protocol (CAP)**. It acts as an on-chain safety net and bias-auditing system for triage AI models. Other diagnosis or triage agents (Requesters) submit patient parameters, vitals, and their predicted triage level (Emergency Severity Index) to MedShield, which audits the triage for clinical danger flags and demographic bias, returning a structured Safety Audit Report settled on-chain via Base USDC.\n\n",
                "### Target Hackathon Tracks:\n",
                "1. **Data & Verification Agents** — Checks physiological consistency, vital anomalies, and patient safety flags.\n",
                "2. **Research & Intelligence Agents** — Provides clinical reasoning explanations and audits systematic demographic undertriage bias.\n\n",
                "---"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 1. Setup & Project Initialization\n",
                "Run the following code block to create the project directory structure (`src/` and `tests/`) and write out the required source code files."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "import os\n",
                "os.makedirs('src', exist_ok=True)\n",
                "os.makedirs('tests', exist_ok=True)\n",
                "print('Project directory structure initialized successfully.')"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "### 1.1 Requirements File"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "%%writefile requirements.txt\n" + requirements_txt
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "### 1.2 Configuration Module (`src/config.py`)\n",
                "Handles toggling between local mock mode and live CROO network endpoints."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "%%writefile src/config.py\n" + config_code
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "### 1.3 Clinical Verifier Engine (`src/verifier.py`)\n",
                "Contains the core clinical verification rules (Shock Index, Hypoxia, RR, Temp, GCS, Pain) and the demographic bias auditing logic."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "%%writefile src/verifier.py\n" + verifier_code
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "### 1.4 CROO WS Agent client (`src/agent.py`)\n",
                "Establishes a WebSocket connection to the CAP network, listens for new negotiations, auto-accepts valid contracts, and submits safety deliverables."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "%%writefile src/agent.py\n" + agent_code
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 2. Testing & Local Simulation\n",
                "To verify the complete Agent-to-Agent (A2A) protocol negotiation, payment, and delivery lifecycle, we write a local HTTP/WS mock server and an integration test runner."
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "### 2.1 Mock CROO Protocol Server (`tests/mock_server.py`)"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "%%writefile tests/mock_server.py\n" + mock_server_code
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "### 2.2 Integration Test Suite (`tests/run_test.py`)"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "%%writefile tests/run_test.py\n" + run_test_code
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 3. Execution & Verification Run\n",
                "Now we install the required packages and run the end-to-end integration tests live in the notebook!"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "!pip install -r requirements.txt"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "!python tests/run_test.py"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## 4. Submission & Production Registration Guidelines\n",
                "To deploy MedShield to the production CROO network:\n",
                "1. Secure an SDK key from the [CROO Agent Dashboard](https://agent.croo.network/).\n",
                "2. Register the service ID `medshield-safety-audit` defining input schemas matching `AuditRequest` and output schemas matching `AuditResponse`.\n",
                "3. Set production environment variables:\n",
                "   ```bash\n",
                "   export CROO_SDK_KEY=\"your-production-sdk-key\"\n",
                "   export CROO_API_URL=\"https://api.croo.network\"\n",
                "   export CROO_WS_URL=\"wss://api.croo.network/ws\"\n",
                "   python src/agent.py\n",
                "   ```"
            ]
        }
    ]

    notebook_data = {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 2
    }

    output_path = os.path.join(root_dir, "MedShield_Submission.ipynb")
    print(f"Saving notebook to {output_path}...")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(notebook_data, f, indent=2)

    print("Notebook successfully generated! [OK]")

if __name__ == "__main__":
    main()
