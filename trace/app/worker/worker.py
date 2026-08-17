import time
import random
import uuid
import asyncio
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler

from app.storage.database import SessionLocal
from app.models.db import Project, Build, Setting
from app.api.api_router import process_log_and_save

MOCK_LOGS = {
    "auth-service": [
        # Pass log
        ("[INFO] Scanning for projects...\n[INFO] Running verify stage\n[INFO] Starting Auth Application...\n[INFO] Listening on port 8081\n[INFO] Build successful. Duration: 12.5 seconds.", "pass", 12.5),
        # Auth Failure log
        ("[INFO] Running compile stage\n[ERROR] [auth-service] SecurityException: credentials invalid\n[ERROR] Failed to authorize user token: Token expired\n[ERROR] at com.trace.auth.TokenValidator.checkToken(TokenValidator.java:102)\n[ERROR] at com.trace.auth.Verify.validate(Verify.java:45)\n[FATAL] Server crash due to auth failure.", "fail", 8.2),
        # Connection Failure log
        ("[INFO] Connecting to keycloak oauth server...\n[ERROR] Connection refused: http://keycloak-server:9000/token\n[WARN] Retrying connection (1/3)\n[ERROR] Connection refused: http://keycloak-server:9000/token\n[FATAL] Authentication host unreachable. Exiting.", "fail", 18.0)
    ],
    "payment-gateway": [
        # Pass log
        ("[INFO] Resolving dependencies...\n[INFO] Running tests...\n[INFO] Test PaymentGatewayTest: passed\n[INFO] Build completed. Duration: 24.1 seconds.", "pass", 24.1),
        # Database Failure
        ("[INFO] Ingesting database migrations...\n[ERROR] psycopg2.OperationalError: could not connect to server: Connection refused\n[ERROR] Is the database server running on host \"db-postgres\" and accepting TCP/IP connections on port 5432?\n[FATAL] Migration failed.", "fail", 5.4),
        # Timeout Failure
        ("[INFO] Triggering payment gateway process check...\n[INFO] Waiting for third party gateway API handshake...\n[WARN] Timeout reached after 10000ms\n[ERROR] TimeoutException: Connection timed out after 10.0 seconds\n[FATAL] Build timed out.", "fail", 32.5)
    ],
    "frontend-app": [
        # Pass log
        ("[INFO] npm install completed\n[INFO] vite build completed\n[INFO] Assets size: 1.2MB\n[INFO] Build successful. Duration: 15.1 seconds.", "pass", 15.1),
        # Syntax Error
        ("[INFO] npm run lint\n[ERROR] src/components/Sidebar.tsx:12:24 - error TS1005: ';' expected.\n[ERROR] src/components/Sidebar.tsx:14:1 - error TS1128: Declaration or statement expected.\n[FATAL] npm run build failed.", "fail", 4.1),
        # Dependency Error
        ("[INFO] npm install\n[ERROR] npm ERR! code ERESOLVE\n[ERROR] npm ERR! ERESOLVE unable to resolve dependency tree\n[ERROR] npm ERR! Found: react@19.0.0\n[ERROR] npm ERR! Could not resolve dependency for @radix-ui/react-slot\n[FATAL] Build failed.", "fail", 9.4)
    ],
    "data-pipeline": [
        # Pass log
        ("[INFO] Starting spark data pipeline...\n[INFO] Processing parquet stream...\n[INFO] Data ingested: 4,500 records\n[INFO] Build successful. Duration: 45.2 seconds.", "pass", 45.2),
        # Out of Memory
        ("[INFO] Allocating memory pool for batch data...\n[ERROR] java.lang.OutOfMemoryError: Java heap space\n[ERROR] at java.base/java.util.Arrays.copyOf(Arrays.java:3512)\n[ERROR] at org.apache.spark.serializer.KryoSerializer.serialize(KryoSerializer.java:120)\n[FATAL] Spark Executor crashed.", "fail", 88.0),
        # Disk Failure
        ("[INFO] Writing temporary batch files to /tmp/scratch...\n[ERROR] IOError: [Errno 28] No space left on device\n[FATAL] Could not complete write buffer. Disk full.", "fail", 14.5)
    ]
}

def generate_mock_build_and_process():
    """
    Generate and process a mock build to simulate real-time live incoming data.
    """
    db = SessionLocal()
    try:
        project_name = random.choice(list(MOCK_LOGS.keys()))
        log_choices = MOCK_LOGS[project_name]
        
        # Pick log template (80% pass, 20% fail for realistic scenario)
        is_pass = random.random() < 0.8
        if is_pass:
            log_tuple = log_choices[0] # The passing log
        else:
            log_tuple = random.choice(log_choices[1:]) # One of the failing logs
            
        raw_log, status, duration = log_tuple
        branch = random.choice(["main", "develop", "feature/auth-refresh", "bugfix/session-leak"])
        commit_id = uuid.uuid4().hex[:8]
        
        print(f"Worker: Auto-generating mock build for project: {project_name} ({status.upper()})")
        
        # Run full backend processing
        process_log_and_save(
            db=db,
            raw_log=raw_log,
            project_name=project_name,
            branch=branch,
            commit_id=commit_id,
            status=status,
            duration=duration,
            trigger="jenkins"
        )
    except Exception as e:
        print(f"Worker simulation error: {e}")
    finally:
        db.close()

def start_worker_loop():
    """
    Start background scheduler simulating live data in worker process.
    """
    print("Worker: Starting background simulation scheduler...")
    
    scheduler = BackgroundScheduler()
    # Trigger build simulation every 15 seconds to simulate incoming logs
    scheduler.add_job(generate_mock_build_and_process, 'interval', seconds=15)
    scheduler.start()
    
    try:
        # Keep process alive
        while True:
            time.sleep(1)
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()

if __name__ == "__main__":
    start_worker_loop()