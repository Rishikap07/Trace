import re

# Regex patterns
PYTHON_LINE_RE = re.compile(r'File "([^"]+)", line (\d+), in (\w+)')
JAVA_LINE_RE = re.compile(r'at ([\w\.\$]+)\.([\w\<]+)\(([^:]+):(\d+)\)')
NODE_LINE_RE = re.compile(r'at ([\w\.]+)?\s*\(?([^:]+):(\d+):(\d+)\)?')

def extract_stack(text: str) -> dict:
    if not text:
        return {"has_trace": False, "trace_depth": 0, "frames": [], "exception_source": None}

    lines = text.split('\n')
    frames = []
    exception_name = None
    exception_msg = None
    
    # Python Traceback parsing
    if "Traceback (most recent call last):" in text or "File \"" in text:
        for line in lines:
            match = PYTHON_LINE_RE.search(line)
            if match:
                frames.append({
                    "file": match.group(1),
                    "line": int(match.group(2)),
                    "function": match.group(3)
                })
        # Try to find the actual exception line (typically the line after the last File frame)
        for i in range(len(lines) - 1, -1, -1):
            if lines[i].strip().startswith("File "):
                if i + 1 < len(lines):
                    err_line = lines[i+1].strip()
                    if ":" in err_line:
                        parts = err_line.split(":", 1)
                        exception_name = parts[0].strip()
                        exception_msg = parts[1].strip()
                break

    # Java Stack Trace parsing
    elif "Exception in thread" in text or "\tat " in text or ".java:" in text:
        # Match standard Exception type
        exc_match = re.search(r'([\w\.]+Exception|[\w\.]+Error):?\s*(.*)', text)
        if exc_match:
            exception_name = exc_match.group(1).split('.')[-1]
            exception_msg = exc_match.group(2).strip()
            
        for line in lines:
            match = JAVA_LINE_RE.search(line)
            if match:
                frames.append({
                    "file": match.group(3),
                    "line": int(match.group(4)),
                    "class_method": f"{match.group(1)}.{match.group(2)}"
                })

    # Node.js stack trace parsing
    elif "    at " in text:
        for line in lines:
            match = NODE_LINE_RE.search(line)
            if match:
                frames.append({
                    "file": match.group(2),
                    "line": int(match.group(3)),
                    "column": int(match.group(4)),
                    "function": match.group(1) or "anonymous"
                })
        # The first line usually contains the error name and message
        first_line = lines[0].strip()
        if ":" in first_line:
            parts = first_line.split(":", 1)
            exception_name = parts[0].strip()
            exception_msg = parts[1].strip()

    # Determine exception source from the first or last frame (typically first frame in trace or last frame)
    exception_source = None
    file_name = None
    line_number = None
    
    if frames:
        # For Python tracebacks, the error happens at the last frame
        # For Java tracebacks, the error starts at the first frame (index 0)
        target_frame = frames[-1] if ("File \"" in text) else frames[0]
        exception_source = target_frame.get("function") or target_frame.get("class_method") or "main"
        file_name = target_frame.get("file")
        line_number = target_frame.get("line")

    return {
        "has_trace": len(frames) > 0,
        "trace_depth": len(frames),
        "frames": frames,
        "exception_name": exception_name or "UnknownException",
        "exception_message": exception_msg or "Build failed during execution",
        "exception_source": exception_source,
        "file_name": file_name,
        "line_number": line_number
    }