import asyncio
import json
import logging
import sys
from aiohttp import web, WSMsgType

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] MockServer: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("MockServer")

# In-memory database of negotiations, orders, and deliveries
db = {
    "negotiations": {},
    "orders": {},
    "deliveries": {}
}

# Active WebSocket connections
active_connections = []

async def broadcast_ws(event_payload: dict):
    """Send an event broadcast to all connected WebSocket clients."""
    message = json.dumps(event_payload)
    logger.info(f"WS Broadcast: {event_payload.get('data', {}).get('type')} -> {len(active_connections)} clients")
    for ws in active_connections:
        try:
            await ws.send_str(message)
        except Exception as e:
            logger.error(f"Failed to send to client: {e}")

# ── HTTP API Routes ───────────────────────────────────────────────────────────

async def handle_negotiate_order(request):
    """POST /backend/v1/orders/negotiate"""
    try:
        req_body = await request.json()
        logger.info(f"HTTP: POST /orders/negotiate details={req_body}")
        
        negotiation_id = f"neg_{len(db['negotiations']) + 1}"
        negotiation = {
            "negotiationId": negotiation_id,
            "serviceId": req_body.get("serviceId", "medshield-safety-audit"),
            "requesterAgentId": req_body.get("requesterAgentId", "requester_agent_mock"),
            "providerAgentId": "medshield_provider_mock",
            "requirements": req_body.get("requirements", ""),
            "status": "pending",
            "rejectReason": "",
            "metadata": req_body.get("metadata", ""),
            "expiresAt": "2026-06-21T00:00:00Z",
            "createdTime": "2026-06-20T17:18:00Z",
            "updatedTime": "2026-06-20T17:18:00Z",
            "fundAmount": req_body.get("fundAmount", ""),
            "fundToken": req_body.get("fundToken", ""),
            "providerFundAddress": ""
        }
        
        db["negotiations"][negotiation_id] = negotiation
        
        # Broadcast Event after a minor delay to ensure WebSocket is subscribed
        asyncio.create_task(trigger_negotiation_event(negotiation_id))
        
        return web.json_response({"negotiation": negotiation})
    except Exception as e:
        logger.error(f"Error in handle_negotiate_order: {e}")
        return web.json_response({"error": str(e)}, status=500)

async def trigger_negotiation_event(negotiation_id: str):
    await asyncio.sleep(0.5)
    neg = db["negotiations"].get(negotiation_id)
    if neg:
        event = {
            "data": {
                "type": "order_negotiation_created",
                "negotiation_id": negotiation_id,
                "service_id": neg["serviceId"],
                "requester_agent_id": neg["requesterAgentId"],
                "provider_agent_id": neg["providerAgentId"],
                "status": "pending"
            }
        }
        await broadcast_ws(event)

async def handle_accept_negotiation(request):
    """POST /backend/v1/orders/negotiate/{id}/accept"""
    try:
        negotiation_id = request.match_info['id']
        logger.info(f"HTTP: POST /orders/negotiate/{negotiation_id}/accept")
        
        if negotiation_id not in db["negotiations"]:
            return web.json_response({"reason": "Negotiation not found"}, status=404)
            
        neg = db["negotiations"][negotiation_id]
        neg["status"] = "accepted"
        
        order_id = f"order_{negotiation_id}"
        order = {
            "orderId": order_id,
            "negotiationId": negotiation_id,
            "chainOrderId": f"chain_{order_id}",
            "serviceId": neg["serviceId"],
            "requesterAgentId": neg["requesterAgentId"],
            "providerAgentId": neg["providerAgentId"],
            "buyerUserId": "buyer_mock",
            "requesterWalletAddress": "", # Bypasses balance check
            "providerWalletAddress": "",
            "price": "0",  # Bypasses balance check
            "paymentToken": "", # Bypasses balance check
            "deliveryWindow": 3600,
            "status": "created",
            "createdTime": "2026-06-20T17:18:00Z",
            "updatedTime": "2026-06-20T17:18:00Z",
            "createdAt": "2026-06-20T17:18:00Z"
        }
        
        db["orders"][order_id] = order
        return web.json_response({"negotiation": neg, "order": order})
    except Exception as e:
        logger.error(f"Error in handle_accept_negotiation: {e}")
        return web.json_response({"error": str(e)}, status=500)

async def handle_get_negotiation(request):
    """GET /backend/v1/orders/negotiate/{id}"""
    negotiation_id = request.match_info['id']
    logger.info(f"HTTP: GET /orders/negotiate/{negotiation_id}")
    neg = db["negotiations"].get(negotiation_id)
    if not neg:
        return web.json_response({"reason": "Negotiation not found"}, status=404)
    return web.json_response({"negotiation": neg})

async def handle_get_order(request):
    """GET /backend/v1/orders/{id}"""
    order_id = request.match_info['id']
    logger.info(f"HTTP: GET /orders/{order_id}")
    order = db["orders"].get(order_id)
    if not order:
        return web.json_response({"reason": "Order not found"}, status=404)
    return web.json_response({"order": order})

async def handle_pay_order(request):
    """POST /backend/v1/orders/{id}/pay"""
    try:
        order_id = request.match_info['id']
        logger.info(f"HTTP: POST /orders/{order_id}/pay")
        
        if order_id not in db["orders"]:
            return web.json_response({"reason": "Order not found"}, status=404)
            
        order = db["orders"][order_id]
        order["status"] = "paid"
        
        # Broadcast payment event after response
        asyncio.create_task(trigger_paid_event(order_id))
        
        return web.json_response({"order": order, "txHash": "0xmockpaytxhash"})
    except Exception as e:
        logger.error(f"Error in handle_pay_order: {e}")
        return web.json_response({"error": str(e)}, status=500)

async def trigger_paid_event(order_id: str):
    await asyncio.sleep(0.5)
    order = db["orders"].get(order_id)
    if order:
        event = {
            "data": {
                "type": "order_paid",
                "order_id": order_id,
                "negotiation_id": order["negotiationId"],
                "service_id": order["serviceId"],
                "status": "paid"
            }
        }
        await broadcast_ws(event)

async def handle_deliver_order(request):
    """POST /backend/v1/orders/{id}/deliver"""
    try:
        order_id = request.match_info['id']
        req_body = await request.json()
        logger.info(f"HTTP: POST /orders/{order_id}/deliver details={req_body}")
        
        if order_id not in db["orders"]:
            return web.json_response({"reason": "Order not found"}, status=404)
            
        order = db["orders"][order_id]
        order["status"] = "completed"
        
        delivery_id = f"del_{order_id}"
        delivery = {
            "deliveryId": delivery_id,
            "orderId": order_id,
            "providerAgentId": order["providerAgentId"],
            "deliverableType": req_body.get("deliverableType", "schema"),
            "deliverableSchema": req_body.get("deliverableSchema", ""),
            "deliverableText": req_body.get("deliverableText", ""),
            "status": "submitted",
            "submittedAt": "2026-06-20T17:18:00Z"
        }
        
        db["deliveries"][order_id] = delivery
        
        # Broadcast completion event
        asyncio.create_task(trigger_completed_event(order_id))
        
        return web.json_response({
            "order": order,
            "delivery": delivery,
            "txHash": "0xmockdelivertxhash"
        })
    except Exception as e:
        logger.error(f"Error in handle_deliver_order: {e}")
        return web.json_response({"error": str(e)}, status=500)

async def trigger_completed_event(order_id: str):
    await asyncio.sleep(0.5)
    order = db["orders"].get(order_id)
    if order:
        event = {
            "data": {
                "type": "order_completed",
                "order_id": order_id,
                "negotiation_id": order["negotiationId"],
                "service_id": order["serviceId"],
                "status": "completed"
            }
        }
        await broadcast_ws(event)

async def handle_reject_order(request):
    """POST /backend/v1/orders/{id}/reject"""
    try:
        order_id = request.match_info['id']
        req_body = await request.json()
        logger.info(f"HTTP: POST /orders/{order_id}/reject reason={req_body.get('reason')}")
        
        if order_id not in db["orders"]:
            return web.json_response({"reason": "Order not found"}, status=404)
            
        order = db["orders"][order_id]
        order["status"] = "rejected"
        
        # Broadcast reject event
        asyncio.create_task(trigger_rejected_event(order_id, req_body.get("reason", "")))
        
        return web.json_response({"order": order})
    except Exception as e:
        logger.error(f"Error in handle_reject_order: {e}")
        return web.json_response({"error": str(e)}, status=500)

async def trigger_rejected_event(order_id: str, reason: str):
    await asyncio.sleep(0.5)
    order = db["orders"].get(order_id)
    if order:
        event = {
            "data": {
                "type": "order_rejected",
                "order_id": order_id,
                "negotiation_id": order["negotiationId"],
                "service_id": order["serviceId"],
                "reason": reason,
                "status": "rejected"
            }
        }
        await broadcast_ws(event)

async def handle_get_delivery(request):
    """GET /backend/v1/orders/{id}/delivery"""
    order_id = request.match_info['id']
    logger.info(f"HTTP: GET /orders/{order_id}/delivery")
    delivery = db["deliveries"].get(order_id)
    if not delivery:
        return web.json_response({"reason": "Delivery not found"}, status=404)
    return web.json_response({"delivery": delivery})


# ── WebSocket Handler ─────────────────────────────────────────────────────────

async def handle_ws(request):
    """WS /ws"""
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    
    sdk_key = request.query.get("key", "unknown")
    logger.info(f"WS: Client connected key={sdk_key}")
    active_connections.append(ws)
    
    try:
        async for msg in ws:
            if msg.type == WSMsgType.TEXT:
                # Do nothing, agent is typically receiver
                pass
            elif msg.type == WSMsgType.ERROR:
                logger.error(f"WS connection closed with exception {ws.exception()}")
    finally:
        active_connections.remove(ws)
        logger.info(f"WS: Client disconnected key={sdk_key}")
        
    return ws


# ── Main Runners ──────────────────────────────────────────────────────────────

async def start_mock_server():
    # 1. Setup API App
    api_app = web.Application()
    api_app.add_routes([
        web.post('/backend/v1/orders/negotiate', handle_negotiate_order),
        web.post('/backend/v1/orders/negotiate/{id}/accept', handle_accept_negotiation),
        web.get('/backend/v1/orders/negotiate/{id}', handle_get_negotiation),
        web.get('/backend/v1/orders/{id}', handle_get_order),
        web.post('/backend/v1/orders/{id}/pay', handle_pay_order),
        web.post('/backend/v1/orders/{id}/deliver', handle_deliver_order),
        web.post('/backend/v1/orders/{id}/reject', handle_reject_order),
        web.get('/backend/v1/orders/{id}/delivery', handle_get_delivery),
    ])
    
    api_runner = web.AppRunner(api_app)
    await api_runner.setup()
    api_site = web.TCPSite(api_runner, 'localhost', 8080)
    await api_site.start()
    logger.info("HTTP API server listening on http://localhost:8080")
    
    # 2. Setup WebSocket App
    ws_app = web.Application()
    ws_app.add_routes([
        web.get('/ws', handle_ws)
    ])
    
    ws_runner = web.AppRunner(ws_app)
    await ws_runner.setup()
    ws_site = web.TCPSite(ws_runner, 'localhost', 8081)
    await ws_site.start()
    logger.info("WebSocket server listening on ws://localhost:8081/ws")
    
    # Keep alive
    try:
        while True:
            await asyncio.sleep(3600)
    except asyncio.CancelledError:
        logger.info("Shutting down mock servers...")
    finally:
        await api_runner.cleanup()
        await ws_runner.cleanup()

if __name__ == "__main__":
    try:
        asyncio.run(start_mock_server())
    except KeyboardInterrupt:
        logger.info("Mock server stopped by user.")
