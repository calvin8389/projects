from proxy_tester.drift_monitor import IPDriftMonitor

proxy = "http://USER:PASS@IP:PORT"

monitor = IPDriftMonitor(
    proxy_url=proxy,
    interval=300,  # 5 分钟
    output_file="ip_drift_log.jsonl",
)

monitor.run_forever()
