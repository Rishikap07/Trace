import socketio

# Create an ASGI-compatible Socket.IO server
sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')
socket_app = socketio.ASGIApp(sio)

@sio.event
async def connect(sid, environ):
    print(f"Client connected: {sid}")
    await sio.emit('connection_response', {'status': 'connected', 'sid': sid}, room=sid)

@sio.event
async def disconnect(sid):
    print(f"Client disconnected: {sid}")

@sio.event
async def ping_server(sid, data):
    await sio.emit('pong_client', {'message': 'pong'}, room=sid)

async def broadcast_new_build(build_data: dict):
    """
    Broadcast a new build event to all connected clients.
    """
    await sio.emit('new_build', build_data)

async def broadcast_notification(notification_data: dict):
    """
    Broadcast a notification event (build failed, summary generated, etc.).
    """
    await sio.emit('notification', notification_data)

async def broadcast_metrics_update(metrics: dict):
    """
    Broadcast updated KPIs to all connected clients.
    """
    await sio.emit('metrics_update', metrics)
