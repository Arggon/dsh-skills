import sys
import time

ESC = chr(27)
sys.stdout.write(ESC + "[?1049h" + ESC + "[2J" + ESC + "[H")
sys.stdout.write("EXPECTED_TUI_TEXT\r\n")
sys.stdout.write("alt-screen fixture ready\r\n")
sys.stdout.flush()
try:
    time.sleep(300)
except KeyboardInterrupt:
    pass
finally:
    sys.stdout.write(ESC + "[?1049l")
    sys.stdout.flush()
