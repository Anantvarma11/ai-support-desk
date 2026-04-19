"""
Start the entire Xmachina Support stack:
  1. Zammad (Docker Compose)
  2. AI Backend (FastAPI)

Usage:
  python start_all.py          # start both
  python start_all.py zammad   # start only Zammad
  python start_all.py backend  # start only AI backend
"""

import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
ZAMMAD_DIR = os.path.join(ROOT, "zammad-docker-compose")
BACKEND_DIR = os.path.join(ROOT, "ai-backend")


def start_zammad():
    print("\n🟡 Starting Zammad (Docker Compose)...")
    subprocess.run(
        ["docker", "compose", "up", "-d"],
        cwd=ZAMMAD_DIR,
        check=True,
    )
    print("✅ Zammad is up → http://localhost:8080")


def start_backend():
    print("\n🟡 Starting AI Backend (FastAPI)...")
    proc = subprocess.Popen(
        [sys.executable, "start.py"],
        cwd=BACKEND_DIR,
    )
    print("✅ AI Backend is up → http://localhost:8000")
    print("   Docs → http://localhost:8000/docs")
    return proc


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "all"

    if target in ("all", "zammad"):
        start_zammad()

    if target in ("all", "backend"):
        if target == "all":
            print("\n⏳ Waiting 3s for Zammad to be ready...")
            time.sleep(3)
        proc = start_backend()
        try:
            proc.wait()
        except KeyboardInterrupt:
            print("\n🛑 Shutting down AI Backend...")
            proc.terminate()


if __name__ == "__main__":
    main()
