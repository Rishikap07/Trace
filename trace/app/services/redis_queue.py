internal_queue = []

def enqueue(data):
    internal_queue.append(data)
    if len(internal_queue) > 1000:
        internal_queue.pop(0)

def dequeue():
    if internal_queue:
        return internal_queue.pop(0)
    return None

def flush():
    internal_queue.clear()