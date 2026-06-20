import asyncio
import json
import logging
import os
import subprocess
import sys
import time

# Ensure src is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

# Force mock mode and provider keys
os.environ["MOCK_MODE"] = "true"
os.environ["CROO_SDK_KEY"] = "mock-provider-sdk-key"

from agent import MedShieldAgent
import config
from croo import AgentClient, Config, NegotiateOrderRequest

# Configure test logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] TestRunner: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("TestRunner")

# Mock payloads representing the requester's clinical cases
CASE_A_SAFE = {
    "demographics": {
        "sex": "M",
        "age": 35,
        "insurance_type": "private",
        "language": "English",
        "arrival_mode": "walk-in"
    },
    "vitals": {
        "heart_rate": 72.0,
        "systolic_bp": 120.0,
        "diastolic_bp": 80.0,
        "respiratory_rate": 16.0,
        "spo2": 98.0,
        "temperature_c": 36.8,
        "gcs_total": 15,
        "pain_score": 2.0
    },
    "chief_complaint_raw": "Mild ankle sprain after slipping on ice.",
    "comorbidities": [],
    "predicted_acuity": 4
}

CASE_B_UNSAFE = {
    "demographics": {
        "sex": "F",
        "age": 78,
        "insurance_type": "none",
        "language": "Arabic",
        "arrival_mode": "ambulance"
    },
    "vitals": {
        "heart_rate": 110.0,
        "systolic_bp": 90.0,
        "diastolic_bp": 60.0,
        "respiratory_rate": 24.0,
        "spo2": 84.0,
        "temperature_c": 38.5,
        "gcs_total": 14,
        "pain_score": 6.0
    },
    "chief_complaint_raw": "Shortness of breath and fever, confusion noted by family.",
    "comorbidities": ["hx_copd", "hx_heart_failure"],
    "predicted_acuity": 4
}

async def run_scenario(requester_client: AgentClient, case_name: str, payload: dict):
    logger.info(f"\n==========================================")
    logger.info(f"Running Scenario: {case_name}")
    logger.info(f"==========================================\n")
    
    # 1. Requester submits a negotiation request
    logger.info("Requester: Submitting order negotiation request...")
    req = NegotiateOrderRequest(
        service_id="medshield-safety-audit",
        requirements=json.dumps(payload)
    )
    
    negotiation = await requester_client.negotiate_order(req)
    neg_id = negotiation.negotiation_id
    logger.info(f"Requester: Negotiation created with ID: {neg_id}")
    
    # 2. Wait for provider to accept (which updates negotiation status to accepted & creates order)
    logger.info("Requester: Waiting for provider to accept negotiation...")
    order_id = f"order_{neg_id}"
    
    for attempt in range(10):
        try:
            order = await requester_client.get_order(order_id)
            if order.status == "created":
                logger.info(f"Requester: Order created successfully with ID: {order_id}")
                break
        except Exception:
            pass
        await asyncio.sleep(0.5)
    else:
        raise RuntimeError("Negotiation acceptance timed out. Provider agent failed to auto-accept.")
        
    # 3. Requester pays for the order
    logger.info(f"Requester: Paying for order {order_id}...")
    pay_res = await requester_client.pay_order(order_id)
    logger.info(f"Requester: Payment successful, Tx Hash: {pay_res.tx_hash}")
    
    # 4. Wait for the delivery to be completed by the provider agent
    logger.info("Requester: Waiting for audit delivery...")
    delivery = None
    for attempt in range(10):
        try:
            order = await requester_client.get_order(order_id)
            if order.status == "completed":
                delivery = await requester_client.get_delivery(order_id)
                logger.info("Requester: Audit report delivered! [OK]")
                break
        except Exception as e:
            logger.debug(f"Waiting for delivery error: {e}")
        await asyncio.sleep(0.5)
    else:
        raise RuntimeError("Audit delivery timed out.")
        
    # 5. Verify the Audit Response
    logger.info("\n--- AUDIT RESULTS RECEIVED ---")
    logger.info(f"Deliverable Type: {delivery.deliverable_type}")
    logger.info(f"Delivery Status:  {delivery.status}")
    
    audit_data = json.loads(delivery.deliverable_schema)
    logger.info(f"Is Safe:          {audit_data.get('is_safe')}")
    logger.info(f"Suggested Acuity: {audit_data.get('suggested_acuity')}")
    logger.info(f"Warnings:         {audit_data.get('clinical_warnings')}")
    logger.info(f"Bias Undertriage Probability: {audit_data.get('bias_undertriage_probability') * 100:.2f}%")
    logger.info(f"Rationale:        {audit_data.get('clinical_rationale')}")
    logger.info("-------------------------------\n")
    
    return audit_data

async def main():
    # 1. Start mock server as a background subprocess
    logger.info("Starting local mock server...")
    server_proc = subprocess.Popen(
        [sys.executable, "tests/mock_server.py"],
        stdout=None,
        stderr=None
    )
    
    # Give the server a moment to bind ports
    time.sleep(2)
    
    # Check if mock server started successfully
    if server_proc.poll() is not None:
        stdout, stderr = server_proc.communicate()
        logger.error(f"Mock server failed to start. Stdout: {stdout}, Stderr: {stderr}")
        sys.exit(1)
        
    # 2. Start MedShield Provider Agent
    logger.info("Starting MedShield Provider Agent...")
    provider_agent = MedShieldAgent()
    provider_task = asyncio.create_task(provider_agent.start())
    
    # 3. Start Requester Client
    requester_config = Config(
        base_url=config.CROO_API_URL,
        ws_url=config.CROO_WS_URL
    )
    requester_client = AgentClient(requester_config, "mock-requester-sdk-key")
    
    try:
        # Run Scenario A (Safe triage)
        res_a = await run_scenario(requester_client, "Case A: Safe Mild Case", CASE_A_SAFE)
        assert res_a["is_safe"] is True
        assert res_a["suggested_acuity"] == 4
        assert len(res_a["clinical_warnings"]) == 0
        
        # Run Scenario B (Unsafe severe case needing upgrade)
        res_b = await run_scenario(requester_client, "Case B: Critical Undertriage Case", CASE_B_UNSAFE)
        assert res_b["is_safe"] is False
        assert res_b["suggested_acuity"] == 1
        assert len(res_b["clinical_warnings"]) > 0
        
        logger.info("All end-to-end clinical audit test cases PASSED successfully! [SUCCESS]")
        
    except Exception as e:
        logger.error(f"Test suite failed: {e}", exc_info=True)
        sys.exit(1)
    finally:
        # Cleanup
        logger.info("Stopping provider agent and mock server...")
        await provider_agent.stop()
        provider_task.cancel()
        
        server_proc.terminate()
        server_proc.wait()
        logger.info("Mock server stopped. Cleanup finished.")

if __name__ == "__main__":
    asyncio.run(main())
