import os
import time
from datetime import datetime

FIFO = "/tmp/my-fifo"
LOGFILE = "/tmp/line_logger.log"
EXIT_CMD = "exit"

def main():
    # Open FIFO for reading AND writing
    fifo_r = open(FIFO, "r")
    fifo_w = open(FIFO, "w")  # anchor writer

    with open(LOGFILE, "a", buffering=1) as log:
        while True:
            line = fifo_r.readline()
            if not line:
                time.sleep(0.1)
                continue

            cmd = line.rstrip("\n")
            ts = datetime.now().isoformat(timespec="seconds")
            log.write(f"{ts} {cmd}\n")

            if cmd == EXIT_CMD:
                break

if __name__ == "__main__":
    main()