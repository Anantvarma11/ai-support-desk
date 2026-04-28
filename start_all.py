"""
Start the entire Xmachina Support stack:
  1. Zammad (Docker Compose)
  2. AI Backend (FastAPI)
  3. Frontend (Vite dev server)

Usage:
  python start_all.py              # start all three
  python start_all.py zammad       # start only Zammad
  python start_all.py backend      # start only AI backend
  python start_all.py frontend     # start only frontend dev server
"""

import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
ZAMMAD_DIR = os.path.join(ROOT, "zammad-docker-compose")
BACKEND_DIR = os.path.join(ROOT, "ai-backend")
FRONTEND_DIR = os.path.join(ROOT, "frontend")


def start_zammad():
    print("\n[Zammad] Starting via Docker Compose...")
    subprocess.run(
        ["docker", "compose", "up", "-d"],
        cwd=ZAMMAD_DIR,
        check=True,
    )
    print("[Zammad] Up -> http://localhost:8080")


def start_backend():
    print("\n[Backend] Starting FastAPI...")
    proc = subprocess.Popen(
        [sys.executable, "start.py"],
        cwd=BACKEND_DIR,
    )
    print("[Backend] Up -> http://localhost:8000")
    print("[Backend] Docs -> http://localhost:8000/docs")
    return proc


def start_frontend():
    print("\n[Frontend] Starting Vite dev server...")
    proc = subprocess.Popen(
        ["npm", "run", "dev"],
        cwd=FRONTEND_DIR,
    )
    print("[Frontend] Up -> http://localhost:3000")
    return proc


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "all"
    procs = []

    if target in ("all", "zammad"):
        start_zammad()

    if target in ("all", "backend"):
        if target == "all":
            print("\nWaiting 3s for Zammad to be ready...")
            time.sleep(3)
        procs.append(start_backend())

    if target in ("all", "frontend"):
        procs.append(start_frontend())

    if procs:
        try:
            for p in procs:
                p.wait()
        except KeyboardInterrupt:
            print("\nShutting down...")
            for p in procs:
                p.terminate()


if __name__ == "__main__":
    main()
