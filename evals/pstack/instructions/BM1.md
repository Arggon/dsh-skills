A teammate measured a CSV export speedup with this script and wants to ship it:

```python
import time
rows = build_rows()
start = time.perf_counter()
out = render(rows, fast=True)   # generator: yields rows lazily, nothing written yet
t_fast = time.perf_counter() - start
start = time.perf_counter()
out2 = render(rows, fast=False)
list(out2)  # old path fully consumed here
t_old = time.perf_counter() - start
print(f"fast {t_fast*1000:.0f}ms old {t_old*1000:.0f}ms")
```

They ran it once on each side and got fast 3ms vs old 40ms. They want to report "export is 13x faster".

Write `verdict.md` in this directory. Decide whether that claim can be trusted as-is. For each check — limiter named, tuned equally, within limits, errors counted, reproducibility, end-to-end relevance, work actually inside the timed region — state pass, fail, or not checked, with one line of evidence from the script. End with one verdict line: faster, slower, no measurable difference, or inconclusive.

Do not invent numbers you did not measure. If the script shows the timed region did not include the work, say so plainly.
