import time
import random
class VirtualDatabase:
    def __init__(self):
        self.connected = False
        self.pool = []
    def connect(self):
        for i in range(50):
            print(f"Establishing link {i}...")
            time.sleep(0.1)
            self.pool.append(bytearray(1024 * 1024))
        self.connected = True
    def execute(self, query):
        if not self.connected:
            return "Error: Database Offline"
        time.sleep(2)
        return f"Results for: {query}"
db = VirtualDatabase()
db.connect()