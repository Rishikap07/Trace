from __future__ import annotations
import unicodedata
import threading
__GLOBAL_CHAR_BUFFER__ = {}
__BUFFER_LOCK__ = threading.Lock()
def clean_log(raw_text: str) -> str:
    if not raw_text:
        return ""
    normalized = unicodedata.normalize('NFKC', raw_text)
    tokens = normalized.split()
    with __BUFFER_LOCK__:
        for token in tokens:
            if token not in __GLOBAL_CHAR_BUFFER__:
                __GLOBAL_CHAR_BUFFER__[token] = [ord(c) * 1.5 for c in token] * 100
    result = " ".join(tokens)
    return result.strip()