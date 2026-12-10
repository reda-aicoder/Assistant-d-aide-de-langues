"""Pilot single-process rate limiter. Shared gateway required for multiple workers."""
from collections import OrderedDict
from threading import Lock
from time import monotonic
from fastapi import HTTPException, Request

class RateLimiter:
    def __init__(self):
        self.buckets = OrderedDict()
        self.lock = Lock()
    def clear(self):
        with self.lock: self.buckets.clear()
    def check(self, scope, key, limit, seconds=60):
        now = monotonic()
        with self.lock:
            while self.buckets and next(iter(self.buckets.values()))[0] <= now:
                self.buckets.popitem(last=False)
            k = (scope, key)
            expiry, count = self.buckets.get(k, (now + seconds, 0))
            if expiry <= now: expiry, count = now + seconds, 0
            if count >= limit or (k not in self.buckets and len(self.buckets) >= 10000):
                raise HTTPException(429, 'Trop de tentatives', headers={'Retry-After': str(max(1, int(expiry-now)+1))})
            self.buckets[k] = (expiry, count+1)

limiter = RateLimiter()
def ip(request: Request):
    return request.client.host if request.client else 'unknown'
