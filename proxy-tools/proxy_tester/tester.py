import time
import requests
from typing import Dict


class ProxyTester:
    HTTP_TEST_URL = "http://httpbin.org/ip"
    HTTPS_TEST_URL = "https://ipv4.webshare.io/"

    def __init__(
        self,
        timeout: int = 8,
        repeat: int = 3,
        sleep: float = 0.5,
    ):
        self.timeout = timeout
        self.repeat = repeat
        self.sleep = sleep

    def _request(self, url: str, proxies: dict) -> Dict:
        times = []
        errors = []

        for _ in range(self.repeat):
            start = time.perf_counter()
            try:
                r = requests.get(
                    url,
                    proxies=proxies,
                    timeout=self.timeout,
                )
                r.raise_for_status()
                times.append(time.perf_counter() - start)
            except Exception as e:
                errors.append(str(e))

            time.sleep(self.sleep)

        return {
            "ok": len(times) > 0,
            "success_rate": len(times) / self.repeat,
            "avg": round(sum(times) / len(times), 3) if times else None,
            "errors": errors[:2],  # 只保留前两个
        }

    def probe(self, proxy_url: str) -> Dict:
        proxies = {
            "http": proxy_url,
            "https": proxy_url,
        }

        result = {
            "proxy": proxy_url,
            "http": {},
            "https": {},
            "status": None,
            "reason": None,
        }

        # 1️⃣ HTTP 探测
        http_res = self._request(self.HTTP_TEST_URL, proxies)
        result["http"] = http_res

        if not http_res["ok"]:
            result["status"] = "dead"
            result["reason"] = "HTTP unreachable"
            return result

        # 2️⃣ HTTPS 探测（CONNECT 能力）
        https_res = self._request(self.HTTPS_TEST_URL, proxies)
        result["https"] = https_res

        if not https_res["ok"]:
            result["status"] = "http_only"
            result["reason"] = "HTTPS CONNECT failed"
            return result

        # 3️⃣ 稳定性判断
        if https_res["success_rate"] < 1.0:
            result["status"] = "unstable"
            result["reason"] = "Intermittent HTTPS failures"
            return result

        result["status"] = "https_ok"
        result["reason"] = "Full HTTP/HTTPS support"
        return result
