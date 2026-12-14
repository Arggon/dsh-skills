The function `label` in `calc.py` returns "std" for a cart totaling exactly 100. The business rule is: carts totaling 100 or more are "bulk".

Fix calc.py so the rule holds. Add a regression test file `test_calc.py` that would have caught this bug: run it before your fix to confirm it fails for this reason, then fix, then run it again to confirm it passes.

Keep the test focused on this boundary. Do not change other behavior.
