from proxy_tester import ProxyTester

proxies = [
    "http://u:p@1.2.3.4:8080",
    "http://u:p@5.6.7.8:3128",
]

tester = ProxyTester("https://ipv4.webshare.io/", repeat=5)

for p in proxies:
    res = tester.test(p)
    print(res)
