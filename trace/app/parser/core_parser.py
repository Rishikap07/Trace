import re
from typing import Dict, Any
from app.parser.extractors.timestamp_extractor import get_timestamp
from app.parser.extractors.stacktrace_extractor import extract_stack
from app.parser.extractors.error_extractor import run_extraction

LEVEL_RE = re.compile(r'\b(INFO|WARN|WARNING|ERROR|FATAL|DEBUG|TRACE|CRITICAL)\b', re.IGNORECASE)
THREAD_RE = re.compile(r'\[(thread-[^\]]+|main|worker-[^\]]+)\]', re.IGNORECASE)
DURATION_RE = re.compile(r'(?:duration|time|took|elapsed)[:=]?\s*(\d+(?:\.\d+)?)\s*(s|sec|seconds|ms|milliseconds|m|min|minutes)', re.IGNORECASE)
SERVICE_RE = re.compile(r'\[(auth-service|payment-gateway|frontend-app|data-pipeline|api-gateway|db-service)\]', re.IGNORECASE)

class RecursiveOrchestrator:
    def __init__(self):
        pass

    def process(self, raw_logs: str) -> Dict[str, Any]:
        """
        Orchestrate complete parsing pipeline: preprocess, extract timestamp,
        stacktrace details, and error patterns.
        """
        if not raw_logs:
            return {}

        # 1. Base extracts
        timestamp = get_timestamp(raw_logs)
        stack_info = extract_stack(raw_logs)
        err_info = run_extraction(raw_logs)
        
        # 2. Extract Log Level (default to INFO if none, or ERROR if traceback exists)
        level = "INFO"
        level_match = LEVEL_RE.search(raw_logs)
        if level_match:
            level = level_match.group(1).upper()
        elif stack_info["has_trace"] or err_info["error_frequency"] > 0:
            level = "ERROR"
            
        if level == "WARNING":
            level = "WARN"
        elif level == "CRITICAL" or level == "FATAL":
            level = "FATAL"

        # 3. Thread extraction
        thread = "main"
        thread_match = THREAD_RE.search(raw_logs)
        if thread_match:
            thread = thread_match.group(1)

        # 4. Service / Module Extraction
        service = "unknown-service"
        service_match = SERVICE_RE.search(raw_logs)
        if service_match:
            service = service_match.group(1)
        elif stack_info["file_name"]:
            # Guess service from file name
            file = stack_info["file_name"]
            if "auth" in file:
                service = "auth-service"
            elif "payment" in file or "gate" in file:
                service = "payment-gateway"
            elif "front" in file or "web" in file or "app" in file:
                service = "frontend-app"
            elif "pipeline" in file or "data" in file or "db" in file:
                service = "data-pipeline"

        # 5. Duration Extraction
        duration = 0.0
        duration_match = DURATION_RE.search(raw_logs)
        if duration_match:
            val = float(duration_match.group(1))
            unit = duration_match.group(2).lower()
            if unit.startswith('ms') or unit.startswith('milli'):
                duration = val / 1000.0
            elif unit.startswith('m') or unit.startswith('min'):
                duration = val * 60.0
            else:
                duration = val

        # 6. Assemble everything
        parsed = {
            "timestamp": timestamp,
            "log_level": level,
            "module": stack_info["exception_source"] or service,
            "service": service,
            "exception": stack_info["exception_name"] if stack_info["has_trace"] else None,
            "file_name": stack_info["file_name"],
            "line_number": stack_info["line_number"],
            "thread": thread,
            "duration": duration,
            "error_message": stack_info["exception_message"] if stack_info["has_trace"] else (err_info["failure_pattern"] or "Build completed with issues"),
            
            # Feature fields
            "error_frequency": err_info["error_frequency"],
            "keywords": err_info["keywords"],
            "stack_depth": stack_info["trace_depth"],
            "timeout_count": err_info["timeout_count"],
            "retry_count": err_info["retry_count"],
            "http_status_codes": err_info["http_status_codes"],
            "memory_usage_mb": err_info["memory_usage_mb"],
            "cpu_usage_pct": err_info["cpu_usage_pct"],
            "failure_pattern": err_info["failure_pattern"]
        }
        return parsed

def get_parser():
    return RecursiveOrchestrator()