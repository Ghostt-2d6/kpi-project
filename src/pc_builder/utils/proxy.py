import random
import time
from typing import Optional
from .logger import with_logging

class AuthProxy:
    def __init__(self):
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36 OPR/114.0.0.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Safari/605.1.15",
            "Mozilla/5.0 (X11; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/117.0"
        ]
        self._auth_token: Optional[str] = None
        self._token_expiry: float = 0

    @with_logging(level=10)
    def authenticate(self):
        self._auth_token = f"PROXY_TKN_{random.randint(10000, 99999)}"
        self._token_expiry = time.time() + 3600
        return self._auth_token

    def get_headers(self) -> dict:
        if not self._auth_token or time.time() > self._token_expiry:
            self.authenticate()
            
        return {
            "User-Agent": random.choice(self.user_agents),
            "Authorization": f"Bearer {self._auth_token}",
            "Accept-Language": "uk-UA,uk;q=0.9,en-US;q=0.8,en;q=0.7"
        }