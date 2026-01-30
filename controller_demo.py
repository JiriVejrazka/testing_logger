#!/usr/bin/env python3

import os
import sys
import socket
import select
import signal
from datetime import datetime

SOCKET_PATH = "/tmp/logger_cmd.sock"
LOGFILE = "/tmp/logger.log"
EXIT_CMD = "exit"

# --- Ignore SIGHUP to survive terminal closure ---
signal.signal(signal.SIGHUP, signal.SIG_IGN)

def log_cmd(log, cmd):
    ts = datetime.now().isoformat(timespec="seconds")
    log.write(f"{ts} {cmd}\n")

def main():
    # --- Unix domain socket setup ---
    try:
        os.unlink(SOCKET_PATH)
    except FileNotFoundError:
        pass

    server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    server.bind(SOCKET_PATH)
    server.listen(5)

    # --- Inputs to monitor ---
    inputs = [server, sys.stdin]
    clients = []

    with open(LOGFILE, "a", buffering=1) as log:
        while True:
            readable, _, _ = select.select(inputs + clients, [], [])

            for src in readable:
                # New socket client
                if src is server:
                    conn, _ = server.accept()
                    clients.append(conn)

                # Keyboard input (stdin)
                elif src is sys.stdin:
                    if not sys.stdin or sys.stdin.closed:
                        inputs.remove(sys.stdin)
                        continue
                    try:
                        line = sys.stdin.readline()
                        if not line:
                            inputs.remove(sys.stdin)
                            continue
                    except OSError:
                        inputs.remove(sys.stdin)
                        continue

                    cmd = line.rstrip("\n")
                    log_cmd(log, cmd)

                    if cmd == EXIT_CMD:
                        return

                # Socket client input
                else:
                    data = src.recv(1024)
                    if not data:
                        src.close()
                        clients.remove(src)
                        continue

                    for line in data.decode().splitlines():
                        cmd = line.rstrip("\n")
                        log_cmd(log, cmd)

                        if cmd == EXIT_CMD:
                            return


if __name__ == "__main__":
    main()
