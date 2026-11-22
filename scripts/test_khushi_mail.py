"""
Interactive Test Script for Agent Khushi Mail & Notifications.
Usage:
  python scripts/test_khushi_mail.py
  python scripts/test_khushi_mail.py --email your_email@gmail.com
"""
import sys
import argparse
from pathlib import Path
import os

# Add root directory
sys.path.insert(0, str(Path(__file__).parent.parent))

from omnicut.core.khushi_mailer import KhushiMailer

def main():
    parser = argparse.ArgumentParser(description="Test Agent Khushi Notifications")
    parser.add_argument("--email", type=str, default=None, help="Your destination email address")
    parser.add_argument("--subject", type=str, default="Live System Check", help="Subject topic")
    args = parser.parse_args()

    mailer = KhushiMailer()
    dest = args.email or os.getenv("ADMIN_EMAIL") or "administrator@omnicut.studio"

    print("=" * 70)
    print("      AGENT KHUSHI NOTIFICATION & DISPATCH TEST")
    print("=" * 70)
    print(f"Destination: {dest}")
    print(f"Agent Name: {mailer.agent_name} ({mailer.agent_title})")

    # Send test message
    msg = mailer.send_notification(
        recipient=dest,
        topic=args.subject,
        content=(
            "Hello! This is Agent Khushi reporting directly from OmniCut AI Studio.\n"
            "All 15 production departments are fully armed with 0.01% editing capabilities.\n"
            "Autonomous Research Scout (TinyFish & GitHub Scout) and Frontier Model Router are online!"
        ),
        urgency="NORMAL",
        trigger_desktop_alert=True
    )

    print("\n[DISPATCH RESULT]")
    print(f"Message ID: {msg.message_id}")
    print(f"Subject: {msg.subject}")
    print(f"Windows Desktop Alert Triggered: {'YES' if msg.desktop_alerted else 'NO'}")
    print(f"Live SMTP Sent: {'YES' if msg.smtp_sent else 'NO (SMTP credentials not yet configured in .env)'}")

    if not msg.smtp_sent:
        print("\n[NOTE ON REAL EMAIL DELIVERY]")
        print("To receive real emails in your personal inbox, add these 4 lines to your .env file:")
        print("  SMTP_HOST=smtp.gmail.com")
        print("  SMTP_PORT=587")
        print("  SMTP_USER=your_email@gmail.com")
        print("  SMTP_PASS=your_16_digit_google_app_password")
        print("Once configured, Khushi will deliver every dispatch directly to your phone/inbox!")

    print("\nAudit record saved to: data/khushi_dispatches.jsonl")

if __name__ == "__main__":
    main()
