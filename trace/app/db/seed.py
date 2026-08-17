import sys
import os
from datetime import datetime, timedelta
import random
import uuid
import numpy as np

# Adjust path to import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.storage.database import engine, Base, SessionLocal
from app.models.db import User, Project, Build, Log, Feature, Prediction, AISummary, Embedding, Setting, Notification
from app.api.auth import get_password_hash
from app.ml.classifier import FAILURE_CLASSES
from app.services.llm import get_text_embedding, _generate_local_fallback_summary

MOCK_LOG_TEMPLATES = {
    "Timeout Failure": """
    [INFO] Starting build stage validation...
    [INFO] Ingesting node modules...
    [WARN] Connection delay to NPM registry mirror.
    [WARN] Retrying registry fetch (1/3)
    [WARN] Connection delay to NPM registry mirror.
    [WARN] Retrying registry fetch (2/3)
    [ERROR] Timeout reached. Job execution time exceeded threshold of 60.0 seconds.
    [FATAL] TimeoutException: Step build timed out.
    """,
    "Connection Failure": """
    [INFO] Initializing client connections...
    [INFO] Ping target keycloak service keycloak.local...
    [ERROR] Connection refused: socket connection failed.
    [ERROR] ConnectionRefusedError: [Errno 111] Connection refused on port 9000
    [FATAL] Unable to connect to authorization endpoint. Exiting.
    """,
    "Authentication Failure": """
    [INFO] Starting deployment verification...
    [INFO] Authenticating agent with registry credentials...
    [ERROR] HTTP 401 Unauthorized: Invalid username or API token.
    [ERROR] Credentials verification failed on artifact-store.internal.
    [FATAL] PermissionDenied: Authentication token has expired.
    """,
    "Dependency Failure": """
    [INFO] Parsing build script manifest requirements.txt...
    [INFO] Downloading package: tensorflow-gpu==2.17.0
    [ERROR] ERROR: No matching distribution found for tensorflow-gpu==2.17.0
    [ERROR] ResolutionException: Failed to resolve package version requirements.
    [FATAL] pip install failed with exit code 1.
    """,
    "Compilation Error": """
    [INFO] Compiling java source files...
    [ERROR] /src/main/java/com/trace/Main.java:23: error: cannot find symbol
        List<String> list = new ArrayList<>();
        ^
      symbol:   class List
      location: class Main
    [FATAL] Compilation failed. 1 error found.
    """,
    "Syntax Error": """
    [INFO] Starting webpack compiler...
    [ERROR] src/App.tsx (12,4): SyntaxError: Unexpected token, expected ","
       9 |   const [state, setState] = useState(null)
      10 |   return (
      11 |     <div>
    > 12 |       <Navbar
         |             ^
      13 |     </div>
    [FATAL] Webpack build failed.
    """,
    "Network Failure": """
    [INFO] Resolving domain name updates.host.local...
    [ERROR] OSError: [Errno -2] Name or service not known
    [ERROR] dns_lookup: DNS query timeout. Resolving failed.
    [FATAL] Network is unreachable. Cannot fetch updates.
    """,
    "Out Of Memory": """
    [INFO] Allocating matrix processing cache...
    [ERROR] java.lang.OutOfMemoryError: Java heap space
        at java.base/java.util.Arrays.copyOf(Arrays.java:3512)
        at org.apache.spark.serializer.KryoSerializer.serialize(KryoSerializer.java:120)
    [FATAL] JVM process terminated by OutOfMemory killer.
    """,
    "Disk Failure": """
    [INFO] Writing temporary assets to /var/cache/builds...
    [ERROR] IOError: [Errno 28] No space left on device
    [ERROR] WriteException: File system write block allocation failed.
    [FATAL] Build agent storage limit reached. Disk full.
    """,
    "Database Failure": """
    [INFO] Starting database migrations...
    [ERROR] sqlalchemy.exc.OperationalError: (psycopg2.OperationalError) FATAL: password authentication failed for user "trace_user"
    [ERROR] Database connection handshake failed.
    [FATAL] Alembic migration failed.
    """,
    "API Failure": """
    [INFO] Sending API response trace...
    [ERROR] Downstream API gateway returned status 502 Bad Gateway
    [ERROR] Response: { "error": "Internal Gateway Timeout" }
    [FATAL] API check failed. Build aborted.
    """,
    "Configuration Error": """
    [INFO] Loading config.yaml parameters...
    [ERROR] ConfigValidationError: key "DATABASE_URL" is missing in default config profile
    [ERROR] Configuration check failed.
    [FATAL] Invalid environment variables.
    """
}

PASS_LOG_TEMPLATE = """
[INFO] Scanning for dependencies...
[INFO] Resolving package lock files...
[INFO] Running compiler optimizations...
[INFO] Test execution started...
[INFO] Running tests for components...
[INFO] 14 tests completed. Status: SUCCESS
[INFO] Compression assets bundle built: 450KB
[INFO] Build completed successfully.
"""

def seed_database():
    db = SessionLocal()
    
    print("Database: Dropping and creating all tables...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("Database tables initialized.")

    # 1. Create Default Users (admin/user)
    print("Seeding Users...")
    admin_user = User(
        username="admin",
        email="admin@trace.io",
        hashed_password=get_password_hash("admin123"),
        role="admin"
    )
    normal_user = User(
        username="user",
        email="user@trace.io",
        hashed_password=get_password_hash("user123"),
        role="user"
    )
    db.add_all([admin_user, normal_user])
    db.commit()

    # 2. Create Default Settings
    print("Seeding Settings...")
    setting = Setting(
        theme="dark",
        ml_model_selection="Random Forest",
        auto_refresh_interval=5,
        openai_api_key=None,
        ollama_url="http://localhost:11434",
        ollama_model="llama3"
    )
    db.add(setting)
    db.commit()

    # 3. Create Projects
    print("Seeding Projects...")
    project_names = ["auth-service", "payment-gateway", "frontend-app", "data-pipeline"]
    projects = []
    for name in project_names:
        p = Project(name=name, description=f"{name} core application pipeline")
        db.add(p)
        db.commit()
        db.refresh(p)
        projects.append(p)

    # 4. Generate 220 Builds over the last 30 days
    print("Generating 220+ Builds and Logs...")
    now = datetime.utcnow()
    
    # We want a 78% pass rate, 22% failure rate overall
    build_statuses = ["pass"] * 170 + ["fail"] * 50
    random.shuffle(build_statuses)
    
    # Pre-train classification mock data for feature distribution
    # Timeout, Connection, Auth, Dependency, Compile, Syntax, Network, OOM, Disk, DB, API, Config
    fail_classes_cycle = FAILURE_CLASSES[:-1] # excludes Unknown
    
    build_count = 0
    for i, status in enumerate(build_statuses):
        build_count += 1
        
        # Pick project and branch
        proj = random.choice(projects)
        branch = random.choice(["main", "develop", "feature/login", "hotfix/cors"])
        commit = uuid.uuid4().hex[:8]
        
        # Calculate random timestamp distributed over last 30 days
        days_ago = random.uniform(0.1, 30.0)
        timestamp = now - timedelta(days=days_ago)
        
        # Duration
        if status == "pass":
            duration = random.uniform(15.0, 50.0)
            raw_log = f"[TIMESTAMP: {timestamp.isoformat()}] " + PASS_LOG_TEMPLATE
            failure_cls = "PASS"
        else:
            duration = random.uniform(2.0, 35.0)
            failure_cls = fail_classes_cycle[i % len(fail_classes_cycle)]
            raw_log = f"[TIMESTAMP: {timestamp.isoformat()}] " + MOCK_LOG_TEMPLATES.get(failure_cls, MOCK_LOG_TEMPLATES["Configuration Error"])
            
        build_ident = f"{proj.name}#{build_count}"
        
        build = Build(
            build_identifier=build_ident,
            project_id=proj.id,
            branch=branch,
            commit_id=commit,
            status=status,
            duration_sec=duration,
            timestamp=timestamp,
            trigger_type=random.choice(["manual", "jenkins"]),
            jenkins_build_number=build_count if random.random() < 0.5 else None
        )
        db.add(build)
        db.commit()
        db.refresh(build)
        
        # Ingest Log
        log = Log(
            build_id=build.id,
            raw_content=raw_log,
            parsed_json={
                "timestamp": timestamp.isoformat(),
                "log_level": "ERROR" if status == "fail" else "INFO",
                "module": proj.name,
                "service": proj.name,
                "exception": "BuildException" if status == "fail" else None,
                "file_name": "main.py" if status == "fail" else None,
                "line_number": 12 if status == "fail" else None,
                "thread": "main",
                "duration": duration,
                "error_message": failure_cls if status == "fail" else "Success"
            }
        )
        db.add(log)
        db.commit()
        db.refresh(log)
        
        # Ingest Feature
        err_freq = random.randint(3, 15) if status == "fail" else 0
        depth = random.randint(2, 10) if status == "fail" else 0
        timeouts = 1 if failure_cls == "Timeout Failure" else 0
        retries = random.randint(1, 3) if failure_cls == "Timeout Failure" or failure_cls == "Connection Failure" else 0
        
        cpu = random.uniform(5.0, 20.0)
        mem = random.uniform(128.0, 512.0)
        if failure_cls == "Out Of Memory":
            cpu = 95.5
            mem = 8192.0
            
        feature = Feature(
            log_id=log.id,
            error_frequency=err_freq,
            keywords=["error", "failed"] if status == "fail" else [],
            stack_depth=depth,
            timeout_count=timeouts,
            retry_count=retries,
            http_status_codes=[502] if failure_cls == "API Failure" else [],
            memory_usage_mb=mem,
            cpu_usage_pct=cpu,
            execution_time=duration,
            pipeline_stage="build" if status == "fail" else "deploy",
            failure_pattern=failure_cls if status == "fail" else None
        )
        db.add(feature)
        db.commit()
        
        # Prediction
        probabilities = {}
        for c in FAILURE_CLASSES:
            probabilities[c] = 0.90 if c == failure_cls else 0.01
            
        prediction = Prediction(
            log_id=log.id,
            model_name="Random Forest",
            predicted_class=failure_cls,
            confidence=0.92 if status == "fail" else 1.00,
            probabilities=probabilities if status == "fail" else None,
            feature_importance={
                "error_frequency": 0.25,
                "stack_depth": 0.20,
                "timeout_count": 0.20,
                "retry_count": 0.15,
                "memory_usage_mb": 0.10,
                "cpu_usage_pct": 0.10
            }
        )
        db.add(prediction)
        db.commit()
        
        # Embedding vector
        emb = Embedding(
            log_id=log.id,
            embedding_vector=get_text_embedding(raw_log)
        )
        db.add(emb)
        db.commit()
        
        # AI Summary (just for 15 failures to save space and speed up seed process)
        if status == "fail" and build_count % 3 == 0:
            ai_info = _generate_local_fallback_summary(
                failure_pattern=failure_cls,
                exception_name="BuildException",
                file_name="runner.go",
                line_number=45,
                log_content=raw_log
            )
            
            md_content = f"""# AI Failure Analysis Report

## Executive Summary
{ai_info['executive_summary']}

## Root Cause Analysis
- **Primary Cause**: {ai_info['root_cause']}
- **Technical Breakdown**: {ai_info['technical_summary']}
- **Severity**: `{ai_info['severity_level']}`
- **Estimated Resolution Time**: `{ai_info['estimated_resolution_time']}`

## Action Plan

### Recommended Immediate Fix
{ai_info['recommended_fix']}

### Long-term Preventive Action
{ai_info['preventive_action']}
"""
            
            ai = AISummary(
                log_id=log.id,
                model_name="local-llama3",
                executive_summary=ai_info["executive_summary"],
                technical_summary=ai_info["technical_summary"],
                root_cause=ai_info["root_cause"],
                recommended_fix=ai_info["recommended_fix"],
                preventive_action=ai_info["preventive_action"],
                severity_level=ai_info["severity_level"],
                estimated_resolution_time=ai_info["estimated_resolution_time"],
                markdown_content=md_content
            )
            db.add(ai)
            db.commit()

    # 5. Seed some notifications
    print("Seeding Notifications...")
    notifications = [
        Notification(type="build_failed", message="Build auth-service#184 FAILED due to Connection Failure.", is_read=False),
        Notification(type="build_completed", message="Build payment-gateway#210 PASSED successfully.", is_read=False),
        Notification(type="ai_summary", message="AI Summary generated for build data-pipeline#190.", is_read=True),
        Notification(type="ml_completed", message="ML re-classification completed for all failures.", is_read=True),
    ]
    db.add_all(notifications)
    db.commit()
    
    db.close()
    print(f"Database seeded successfully! Created {build_count} builds, logs, and prediction vectors.")

if __name__ == "__main__":
    seed_database()
