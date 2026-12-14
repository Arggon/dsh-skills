import time, statistics
def work(n): return sum(range(n))
for label, fn in [("A", lambda: work(2000)), ("B", lambda: work(1000))]:
    ts = []
    for _ in range(3):
        s = time.perf_counter(); fn(); ts.append(time.perf_counter() - s)
    print(label, [round(t*1000,1) for t in ts], "median_ms", round(statistics.median(ts)*1000,1))
