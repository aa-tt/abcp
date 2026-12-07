from collections import deque
import time


class RateLimiter:
    """
    Allows up to max_requests within time_window seconds.
    Extra requests are rejected.
    """
    def __init__(self, max_requests: int, time_window: float):
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = deque()
    
    def allow_request(self) -> bool:
        now = time.time()
        # Remove expired requests
        while self.requests and self.requests[0] <= now - self.time_window:
            self.requests.popleft()
        
        if len(self.requests) >= self.max_requests:
            return False
        
        self.requests.append(now)
        return True

class Throttler:
    """
    Gradually slows requests when threshold is exceeded.
    """

    def __init__(self, threshold, delay_per_extra_request):
        self.threshold = threshold
        self.delay_per_extra_request = delay_per_extra_request
        self.requests = deque()

    def process_request(self):
        now = time.time()

        # Keep last minute's requests
        while self.requests and self.requests[0] <= now - 60:
            self.requests.popleft()

        self.requests.append(now)

        overload = max(0, len(self.requests) - self.threshold)

        if overload > 0:
            delay = overload * self.delay_per_extra_request
            print(f"THROTTLING: sleeping {delay:.2f}s")
            time.sleep(delay)

        return True

# ------------------- Demo -------------------

rate_limiter = RateLimiter(max_requests=5, time_window=10)
throttler = Throttler(threshold=5, delay_per_extra_request=0.5)

print("=== Rate Limiting ===")
for i in range(8):
    if rate_limiter.allow_request():
        print(f"Request {i + 1}: ALLOWED")
    else:
        print(f"Request {i + 1}: REJECTED (429 Too Many Requests)")

print("\n=== Throttling ===")
for i in range(8):
    start = time.time()
    throttler.process_request()
    elapsed = time.time() - start
    print(f"Request {i + 1}: processed in {elapsed:.2f}s")