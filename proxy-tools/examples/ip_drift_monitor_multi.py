import json
import time
from proxy_tester.drift_monitor import IPDriftMonitor

INTERVAL = 300  # 5 分钟

with open("config/proxies_iproyal.json") as f:
    proxies = json.load(f)

monitors = []

for p in proxies:
    monitors.append(
        IPDriftMonitor(
            proxy_url=p["proxy"],
            interval=INTERVAL,
            output_file=f"ip_drift_{p['name']}.jsonl",
        )
    )

print(f"[INFO] Loaded {len(monitors)} proxies")

while True:
    for m in monitors:
        record = m._check_once()

        with open(m.output_file, "a") as f:
            import json as _json
            f.write(_json.dumps(record) + "\n")

        if record.get("ok"):
            print(f"[OK] {record['ts']} {m.output_file} IP={record['ip']}")
        else:
            print(f"[FAIL] {record['ts']} {m.output_file} {record['error']}")

    time.sleep(INTERVAL)
