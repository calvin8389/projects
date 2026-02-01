import time
import json
import requests
from datetime import datetime
from typing import Dict


class IPDriftMonitor:
    CHECK_URL = "https://ipv4.webshare.io/"

    def __init__(
        self,
        proxy_url: str,
        interval: int = 300,
        timeout: int = 8,
        output_file: str = "ip_drift_log.jsonl",
    ):
        self.proxy_url = proxy_url
        self.interval = interval
        self.timeout = timeout
        self.output_file = output_file

        self.proxies = {
            "http": proxy_url,
            "https": proxy_url,
        }

    def _check_once(self) -> Dict:
        ts = datetime.utcnow().isoformat()
        try:
            start = time.perf_counter()
            r = requests.get(
                self.CHECK_URL,
                proxies=self.proxies,
                timeout=self.timeout,
            )
            r.raise_for_status()
            latency = round(time.perf_counter() - start, 3)

            ip = r.text.strip()

            return {
                "ts": ts,
                "ok": True,
                "ip": ip,
                "latency": latency,
            }
        except Exception as e:
            return {
                "ts": ts,
                "ok": False,
                "error": str(e),
            }

    def run_forever(self):
        print(f"[INFO] Starting IP drift monitor for {self.proxy_url}")
        print(f"[INFO] Interval: {self.interval}s")

        while True:
            record = self._check_once()

            with open(self.output_file, "a") as f:
                f.write(json.dumps(record) + "\n")

            if record.get("ok"):
                print(f"[OK] {record['ts']} IP={record['ip']} latency={record['latency']}s")
            else:
                print(f"[FAIL] {record['ts']} error={record['error']}")

            time.sleep(self.interval)
