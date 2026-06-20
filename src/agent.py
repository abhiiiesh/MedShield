import asyncio
import json
import logging
import os
import sys

# Ensure src is in python path
sys.path.insert(0, os.path.dirname(__file__))

from croo import (
    AgentClient, Config, EventType, Event,
    DeliverOrderRequest, DeliverableType
)
import config
from verifier import audit_triage, AuditRequest, AuditResponse

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("MedShieldAgent")


class MedShieldAgent:
    def __init__(self):
        # 1. Load config
        self.croo_config = Config(
            base_url=config.CROO_API_URL,
            ws_url=config.CROO_WS_URL
        )
        self.client = AgentClient(self.croo_config, config.CROO_SDK_KEY)
        self.stream = None
        self.running = False

    async def start(self):
        logger.info(f"Starting MedShield Agent...")
        logger.info(f"CROO API URL: {config.CROO_API_URL}")
        logger.info(f"CROO WS URL:  {config.CROO_WS_URL}")
        
        # 2. Connect WebSocket
        self.stream = await self.client.connect_websocket()
        self.running = True
        
        # 3. Register Event Listeners
        self.stream.on(EventType.NEGOTIATION_CREATED, self.on_negotiation_created)
        self.stream.on(EventType.ORDER_PAID, self.on_order_paid)
        self.stream.on(EventType.ORDER_COMPLETED, self.on_order_completed)
        self.stream.on(EventType.ORDER_REJECTED, self.on_order_rejected)
        
        logger.info("MedShield Agent is ONLINE and listening for events [OK]")
        
        # 4. Keep alive
        while self.running:
            await asyncio.sleep(1)

    async def stop(self):
        logger.info("Stopping MedShield Agent...")
        self.running = False
        if self.stream:
            await self.stream.close()
        await self.client.close()
        logger.info("MedShield Agent stopped.")

    # ── Event Handlers ────────────────────────────────────────────────────────

    def on_negotiation_created(self, e: Event):
        logger.info(f"Received negotiation request: {e.negotiation_id}")
        # Launch async handler
        asyncio.create_task(self._handle_negotiation(e.negotiation_id))

    def on_order_paid(self, e: Event):
        logger.info(f"Order payment confirmed on-chain: {e.order_id}")
        # Launch async handler
        asyncio.create_task(self._handle_delivery(e.order_id))

    def on_order_completed(self, e: Event):
        logger.info(f"Order completed successfully: {e.order_id}")

    def on_order_rejected(self, e: Event):
        logger.warning(f"Order rejected: {e.order_id}")

    # ── Async Core Operations ──────────────────────────────────────────────────

    async def _handle_negotiation(self, negotiation_id: str):
        try:
            negotiation = await self.client.get_negotiation(negotiation_id)
            logger.info(f"Negotiation Details: service={negotiation.service_id}, requester={negotiation.requester_agent_id}")
            
            # Auto-accept all incoming valid requests for our service
            logger.info(f"Accepting negotiation {negotiation_id}...")
            await self.client.accept_negotiation(negotiation_id)
            logger.info(f"Negotiation accepted successfully [OK]")
        except Exception as ex:
            logger.error(f"Error handling negotiation {negotiation_id}: {ex}", exc_info=True)

    async def _handle_delivery(self, order_id: str):
        try:
            logger.info(f"Processing order {order_id}...")
            
            # 1. Fetch Order and Negotiation to read the requirements (input payload)
            order = await self.client.get_order(order_id)
            negotiation = await self.client.get_negotiation(order.negotiation_id)
            
            logger.info(f"Raw requirements string: {negotiation.requirements}")
            
            # 2. Parse Requirements
            try:
                payload_dict = json.loads(negotiation.requirements)
                audit_req = AuditRequest(**payload_dict)
            except Exception as parse_err:
                logger.error(f"Failed to parse requirements payload: {parse_err}")
                # Reject order if input parameters are invalid/malformed
                await self.client.reject_order(order_id, f"Invalid requirements payload: {parse_err}")
                return
            
            # 3. Execute Triage Verification & Bias Auditing
            logger.info("Executing clinical verification & demographic bias audit...")
            audit_res = audit_triage(audit_req)
            logger.info(f"Audit completed: is_safe={audit_res.is_safe}, suggested_acuity={audit_res.suggested_acuity}")
            
            # 4. Prepare Delivery
            deliver_req = DeliverOrderRequest(
                deliverable_type=DeliverableType.SCHEMA,
                deliverable_schema=audit_res.model_dump_json()
            )
            
            # 5. Submit Delivery to CROO
            logger.info(f"Submitting delivery for order {order_id}...")
            await self.client.deliver_order(order_id, deliver_req)
            logger.info(f"Order {order_id} successfully delivered [OK]")
            
        except Exception as ex:
            logger.error(f"Error executing delivery for order {order_id}: {ex}", exc_info=True)
            try:
                await self.client.reject_order(order_id, f"Internal execution error: {ex}")
            except Exception as reject_ex:
                logger.error(f"Failed to reject order: {reject_ex}")


# ── Executable Entrypoint ────────────────────────────────────────────────────

if __name__ == "__main__":
    agent = MedShieldAgent()
    loop = asyncio.get_event_loop()
    try:
        loop.run_until_complete(agent.start())
    except KeyboardInterrupt:
        logger.info("KeyboardInterrupt received, shutting down...")
        loop.run_until_complete(agent.stop())
    finally:
        loop.close()
