import re
from datetime import datetime

# Regexes for common timestamp formats
TIMESTAMP_PATTERNS = [
    re.compile(r'(\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?Z?)'),
    re.compile(r'(\d{2}/\d{2}/\d{2,4} \d{2}:\d{2}:\d{2}(?:\.\d+)?)'),
    re.compile(r'\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\]'),
    re.compile(r'\[(\d{2}:\d{2}:\d{2})\]'), # time only
]

def get_timestamp(log_line: str) -> str:
    if not log_line:
        return datetime.utcnow().isoformat() + "Z"
        
    for pattern in TIMESTAMP_PATTERNS:
        match = pattern.search(log_line)
        if match:
            ts_str = match.group(1)
            # Try to parse it or just return the string format
            try:
                if len(ts_str) == 8: # Time only format, e.g. 12:00:00
                    now = datetime.utcnow()
                    return f"{now.strftime('%Y-%m-%d')}T{ts_str}Z"
                return ts_str
            except Exception:
                pass
                
    # Default fallback
    return datetime.utcnow().isoformat() + "Z"