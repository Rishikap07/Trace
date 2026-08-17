from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import socketio
from app.api import auth, api_router, health
from app.storage.database import Base, engine
from app.services.socket_server import socket_app, sio

fastapi_app = FastAPI(title="TRACE System - Professional Observability Backend")

# Setup CORS middleware to allow requests from the React frontend
fastapi_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@fastapi_app.on_event("startup")
def startup_logic():
    print("Initializing system database kernels...")
    try:
        Base.metadata.create_all(bind=engine)
        print("Database initialized successfully.")
    except Exception as e:
        print(f"Error during startup database creation: {e}")

@fastapi_app.get("/")
def root():
    return {
        "status": "Virtual Kernel Active",
        "api_docs": "/docs",
        "service": "TRACE Observability Backend"
    }

# Register API routers
fastapi_app.include_router(health.router)
fastapi_app.include_router(auth.router)
fastapi_app.include_router(api_router.router)

# Wrap FastAPI with the Socket.IO ASGI application so that the root ASGI app handles both
# normal HTTP routes and WebSocket connections under the same port/server.
app = socketio.ASGIApp(sio, other_asgi_app=fastapi_app)