import os
import json
import hashlib
from typing import Dict, Any, List
import numpy as np

# Optional imports
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

try:
    import ollama
except ImportError:
    ollama = None

try:
    from sentence_transformers import SentenceTransformer
    model_st = SentenceTransformer('all-MiniLM-L6-v2')
except Exception:
    model_st = None

# Simple in-memory response cache
LLM_CACHE: Dict[str, Dict[str, Any]] = {}

def get_text_embedding(text: str) -> List[float]:
    """
    Generate a 384-dimensional dense vector representing the log text.
    Uses SentenceTransformer if available, else a robust TF-IDF fallback vectorizer.
    """
    if not text:
        return [0.0] * 384

    if model_st is not None:
        try:
            emb = model_st.encode(text[:5000])
            return emb.tolist()
        except Exception:
            pass

    # TF-IDF Fallback Vectorizer (384 dimensions)
    # Extract terms and hash them to bins
    vector = np.zeros(384)
    words = text.lower().split()
    for word in words[:2000]:
        h = int(hashlib.md5(word.encode('utf-8')).hexdigest(), 16)
        idx = h % 384
        # Add tf-idf weight representation (higher weight for rare/special terms)
        weight = 2.0 if any(err in word for err in ["err", "fail", "exception", "fatal", "exit"]) else 1.0
        vector[idx] += weight
        
    # L2 normalize
    norm = np.linalg.norm(vector)
    if norm > 0:
        vector = vector / norm
        
    return vector.tolist()

def generate_ai_summary(
    log_content: str, 
    failure_pattern: str,
    exception_name: str = None,
    file_name: str = None,
    line_number: int = None,
    openai_key: str = None, 
    ollama_url: str = None, 
    ollama_model: str = "llama3"
) -> Dict[str, Any]:
    """
    Generate Executive & Technical Summary, Root Cause, Recommended Fix,
    Preventive Action, Severity, and Estimated Resolution Time.
    Outputs in Markdown and supports OpenAI, Ollama, and Local Template fallbacks.
    """
    # 1. Check Cache
    cache_key = hashlib.md5(f"{failure_pattern}_{exception_name}_{file_name}_{line_number}_{log_content[:200]}".encode()).hexdigest()
    if cache_key in LLM_CACHE:
        return LLM_CACHE[cache_key]

    prompt = f"""
    Analyze the following build failure log and extract details:
    Failure Pattern: {failure_pattern}
    Exception: {exception_name or "None"}
    Location: File {file_name or "unknown"}, Line {line_number or "unknown"}
    
    Log excerpt:
    {log_content[:2000]}
    
    Provide the analysis strictly in JSON format with these exact keys:
    - executive_summary: A high-level description of what failed.
    - technical_summary: Deep-dive into technical details and stack frames.
    - root_cause: Direct cause of the failure (e.g. invalid config, missing library, connection reset).
    - recommended_fix: Clear actionable step to fix this build immediately.
    - preventive_action: Step to prevent this from happening in future builds.
    - severity_level: LOW, MEDIUM, HIGH, or CRITICAL.
    - estimated_resolution_time: Duration estimate (e.g. 5m, 15m, 1h, 2h).
    """

    summary_data = None

    # 2. Try OpenAI
    if openai_key and OpenAI is not None:
        try:
            client = OpenAI(api_key=openai_key)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": "You are an expert Devops and CI/CD Engineer analyzing build logs."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=1000
            )
            res_text = response.choices[0].message.content
            summary_data = json.loads(res_text)
        except Exception as e:
            print(f"OpenAI completion failed: {e}")

    # 3. Try Ollama
    if not summary_data and ollama_url and ollama is not None:
        try:
            # We can use the ollama library or simple request
            response = ollama.generate(
                model=ollama_model,
                prompt=f"System: Return JSON only.\nUser: {prompt}",
                options={"temperature": 0.2}
            )
            res_text = response['response']
            # Find JSON block
            json_start = res_text.find('{')
            json_end = res_text.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                summary_data = json.loads(res_text[json_start:json_end])
        except Exception as e:
            print(f"Ollama completion failed: {e}")

    # 4. Local Template Fallback Engine (Guarantees zero-failure and provides realistic summaries)
    if not summary_data:
        summary_data = _generate_local_fallback_summary(
            failure_pattern=failure_pattern,
            exception_name=exception_name,
            file_name=file_name,
            line_number=line_number,
            log_content=log_content
        )

    # 5. Formulate Markdown string representation
    md_content = f"""# AI Failure Analysis Report

## Executive Summary
{summary_data['executive_summary']}

## Root Cause Analysis
- **Primary Cause**: {summary_data['root_cause']}
- **Technical Breakdown**: {summary_data['technical_summary']}
- **Severity**: `{summary_data['severity_level']}`
- **Estimated Resolution Time**: `{summary_data['estimated_resolution_time']}`

## Action Plan

### Recommended Immediate Fix
{summary_data['recommended_fix']}

### Long-term Preventive Action
{summary_data['preventive_action']}
"""
    summary_data["markdown_content"] = md_content
    
    # Cache and return
    LLM_CACHE[cache_key] = summary_data
    return summary_data

def _generate_local_fallback_summary(
    failure_pattern: str,
    exception_name: str,
    file_name: str,
    line_number: int,
    log_content: str
) -> Dict[str, Any]:
    """
    Template-driven local rule engine to generate high-fidelity, customized summaries.
    """
    pattern = failure_pattern or "Unknown Failure"
    exception = exception_name or "ProcessExitError"
    loc = f"file '{file_name}' at line {line_number}" if file_name else "unknown location"

    # Default values
    exec_sum = f"The pipeline build failed due to a {pattern.lower()} trace inside {loc}."
    tech_sum = f"The build script terminated abruptly after encountering a {exception} exception."
    cause = f"An unhandled {exception} occurred during execution of the build script."
    fix = "Review the execution logs and test suite output, then verify local code changes before re-triggering."
    prevent = "Introduce unit testing and syntax validations to pre-check code during commits."
    severity = "MEDIUM"
    est_time = "15m"

    if pattern == "Out Of Memory":
        exec_sum = "The build process failed because the allocated memory limit was exceeded (Out of Memory)."
        tech_sum = f"The JVM/Node runtime threw an '{exception}' exception while allocating heap objects, causing the kernel to trigger an OOM kill."
        cause = "The program consumed more RAM than the memory limit allowed, likely due to a memory leak or oversized dataset."
        fix = "Increase the memory limit in settings (e.g. NODE_OPTIONS='--max-old-space-size=4096' or gradle JVM options) or optimize memory footprint."
        prevent = "Set up heap dump analysis on build systems and implement strict memory profiling during CI runs."
        severity = "HIGH"
        est_time = "30m"

    elif pattern == "Timeout Failure":
        exec_sum = "The build pipeline timed out while waiting for a step or external resource to complete."
        tech_sum = "The pipeline execution duration exceeded the maximum threshold allowed for this build stage, triggering a SIGTERM exit."
        cause = "A network call hung indefinitely, a test block did not resolve, or an external download was extremely slow."
        fix = "Verify the health of the downstream APIs, increase the stage timeout setting, or use a faster artifact registry mirror."
        prevent = "Implement socket timeout limits on all network requests and introduce connection retry thresholds."
        severity = "HIGH"
        est_time = "10m"

    elif pattern == "Connection Failure":
        exec_sum = "The build agent could not connect to a downstream database, API gateway, or third-party service."
        tech_sum = f"A socket connection request failed with a connection refused exception ({exception}) at {loc}."
        cause = "The destination service is offline, firewall rules blocked the port, or the connection parameters are incorrect."
        fix = "Confirm that the target service is online, verify the port bindings, and check network accessibility from the build runner."
        prevent = "Add network dependency pre-flight checks and setup automated status monitoring for downstream endpoints."
        severity = "HIGH"
        est_time = "20m"

    elif pattern == "Authentication Failure":
        exec_sum = "The build failed because credentials (API keys, passwords, or tokens) were invalid or expired."
        tech_sum = "The build agent received an HTTP 401 Unauthorized or permission denied response when accessing a secured resource."
        cause = "A credentials key was rotated, environmental variable token was not set, or the IAM permissions are insufficient."
        fix = "Update the build credentials or API token in settings and ensure environmental variables are properly injected."
        prevent = "Use short-lived vault credentials, automate credential rotations, and verify token expiry schedules."
        severity = "CRITICAL"
        est_time = "10m"

    elif pattern == "Dependency Failure":
        exec_sum = "The build failed because package dependencies could not be resolved or downloaded."
        tech_sum = "The package manager (npm, pip, or gradle) threw a package download or resolution failure while parsing dependencies."
        cause = "A package version was deleted from the registry, the registry is down, or there is a lockfile conflict."
        fix = "Clear the local cache (e.g. npm cache clean --force), inspect the lockfile for conflicts, and ensure the registry URL is reachable."
        prevent = "Host critical dependencies in a local private registry mirror (like Nexus or Artifactory) to isolate build agent network risks."
        severity = "HIGH"
        est_time = "15m"

    elif pattern == "Compilation Error" or pattern == "Syntax Error":
        exec_sum = f"The build failed because the code did not compile due to a syntax issue in {loc}."
        tech_sum = f"The compiler threw a syntax/parse error: '{exception}' while interpreting the source files."
        cause = "Missing brackets, incorrect type castings, or using language features incompatible with the runner's interpreter version."
        fix = f"Correct the syntax error reported in {file_name} at line {line_number} and commit the fix."
        prevent = "Integrate pre-commit git hooks to run linters (ESLint, Flake8) locally before pushing code."
        severity = "MEDIUM"
        est_time = "5m"

    elif pattern == "Network Failure":
        exec_sum = "The pipeline encountered a general DNS or network socket exception during resource resolution."
        tech_sum = f"Name resolution failed or socket write errors occurred with code {exception}."
        cause = "Build agent lost internet connection, DNS servers are unresponsive, or route table rules are misconfigured."
        fix = "Verify build agent networking status, test ping to a stable endpoint, and check proxy parameters."
        prevent = "Configure reliable secondary DNS servers and build network auto-retry capabilities in code wrappers."
        severity = "HIGH"
        est_time = "30m"

    elif pattern == "Disk Failure":
        exec_sum = "The build failed because there was no storage space left on the build agent system."
        tech_sum = "FileSystem threw write failure logs indicating 'no space left on device' or drive allocation limits exceeded."
        cause = "Uncleaned docker volumes, large cache accumulations, or oversized logs filled up the agent disk storage."
        fix = "Run a system cleanup (e.g. docker system prune -af) or request an increase in storage allocation for the runner."
        prevent = "Automate disk cleanup cron tasks and establish alerts when disk usage exceeds 85%."
        severity = "CRITICAL"
        est_time = "5m"

    elif pattern == "Database Failure":
        exec_sum = "The build system failed to run migrations or complete unit tests due to database connectivity errors."
        tech_sum = f"Database driver returned a fatal connection handshake error: {exception}."
        cause = "Database server crashed, credentials expired, or migration scripts contain SQL syntax errors."
        fix = "Verify the database status, test manual connection with credentials, and inspect migration files."
        prevent = "Utilize isolated transactional rollbacks for tests and maintain secondary read replicas."
        severity = "HIGH"
        est_time = "20m"

    elif pattern == "API Failure":
        exec_sum = "The build was terminated because an external API returned an invalid response or status code."
        tech_sum = f"Downstream HTTP endpoint returned a non-success response containing {exception}."
        cause = "The API endpoint has modified its schema, is rate limiting the build agent, or is currently experiencing downtime."
        fix = "Check downstream API documentation for schema changes, implement rate limit delays, or retry."
        prevent = "Incorporate robust API version pin policies and mock external APIs in unit test suites."
        severity = "MEDIUM"
        est_time = "15m"

    elif pattern == "Configuration Error":
        exec_sum = "The build failed due to an invalid environment setting or config parameter."
        tech_sum = f"Parser returned config validation exceptions when reading configurations: {exception}."
        cause = "Wrong variable formats, missing mandatory config keys, or incorrect syntax in yaml/json config files."
        fix = "Cross-validate config files against configuration schema specifications and recheck env variables."
        prevent = "Deploy schema validation tests (e.g. pydantic schema checks) on configurations on startup."
        severity = "MEDIUM"
        est_time = "10m"

    return {
        "executive_summary": exec_sum,
        "technical_summary": tech_sum,
        "root_cause": cause,
        "recommended_fix": fix,
        "preventive_action": prevent,
        "severity_level": severity,
        "estimated_resolution_time": est_time
    }
