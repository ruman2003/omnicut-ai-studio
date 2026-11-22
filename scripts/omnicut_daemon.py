"""
OmniCut Local Autonomous Engine Daemon.
Runs continuously on the local machine when active,
utilizing residential IP for high-speed, 0-bot-block ingestion and rendering.
Paces publications to an optimal 15-minute interval.
"""
import time
import sys
import os
from pathlib import Path

# Ensure package is on sys.path
root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

from omnicut.config import config
from omnicut.core.company import OmniCutCompany

def main():
    print("=" * 65)
    print("  OMNICUT AI STUDIO - 24/7 AUTONOMOUS RESIDENTIAL DAEMON")
    print(f"  Pacing Interval: {config.publish_interval_seconds}s (15 min)")
    print(f"  Target Resolution: {config.target_width}x{config.target_height}")
    print(f"  Audience Quota: 55% Indian | 45% International")
    print("=" * 65)

    company = OmniCutCompany(target_w=config.target_width, target_h=config.target_height)
    consecutive_empty = 0

    while True:
        try:
            print("\n" + "-" * 50)
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Commencing Autonomous Pipeline Cycle...")
            result = company.process_cycle()
            print("Cycle Status:", result.get("status"))

            if result.get("status") == "SUCCESS_RENDERED":
                print(f"Successfully rendered: {result.get('output_path')}")
                consecutive_empty = 0
                print(f"Sleeping for {config.publish_interval_seconds}s to maintain Instagram algorithm pace...")
                time.sleep(config.publish_interval_seconds)
            elif result.get("status") == "QUEUE_EMPTY":
                consecutive_empty += 1
                sleep_time = min(300, 30 * consecutive_empty)
                print(f"Queue idle. Next check in {sleep_time}s...")
                time.sleep(sleep_time)
            elif result.get("status") == "SKIPPED":
                print(f"Moment skipped ({result.get('reason')}). Checking next item in 10s...")
                time.sleep(10)
            else:
                print("Cycle completed. Pausing for 60s...")
                time.sleep(60)

        except KeyboardInterrupt:
            print("\nDaemon terminated by operator.")
            break
        except Exception as e:
            print(f"Unexpected cycle exception: {e}")
            time.sleep(60)

if __name__ == "__main__":
    main()
