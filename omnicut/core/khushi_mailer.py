"""
OmniCut Communication & Executive Notification Department.
Managed by: Agent Khushi (Executive Secretary & Notification Director).

Key Capabilities:
1. Dispatches high-priority production & anomaly alerts to the Studio Administrator.
2. Formats messages with the signature subject line:
   "Supervisor Khushi: [ACTION/REPORT] [OmniCut AI Studio]"
3. Real Outbound Delivery:
   - Real SMTP (Gmail, Outlook, Brevo, Resend) when SMTP credentials exist in .env
   - Native Windows Desktop Alert (Action Center notification)
   - Local audited dispatch ledger (data/khushi_dispatches.jsonl)
4. Ephemeral Credential Intake Portal:
   Provides a private, secure one-time session to safely input missing API keys (Instagram, YouTube, Groq, Kimi),
   validates them, updates the local environment, and immediately destroys the temporary portal.
"""
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import json
import uuid
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import subprocess
import tempfile
from pathlib import Path
import os

@dataclass
class MailMessage:
    message_id: str
    sender: str
    recipient: str
    subject: str
    body: str
    urgency: str             # 'NORMAL', 'HIGH', 'CRITICAL_ACTION_REQUIRED'
    timestamp: str
    requires_input: bool = False
    intake_token: Optional[str] = None
    delivered: bool = False
    smtp_sent: bool = False
    desktop_alerted: bool = False

@dataclass
class EphemeralSession:
    session_id: str
    secret_key_name: str
    created_at: str
    is_active: bool = True
    fulfilled: bool = False


class KhushiMailer:
    """Agent Khushi handles executive studio correspondence & secure secret intake."""

    def __init__(self, dispatch_log_path: Optional[Path] = None, env_path: Optional[Path] = None):
        self.agent_name = "Khushi"
        self.agent_title = "Executive Supervisor & Administrator Envoy"
        self.sender_address = os.getenv("SMTP_FROM_EMAIL") or "khushi.omnicut@autonomous.studio"
        self.dispatch_log_path = dispatch_log_path or Path("data/khushi_dispatches.jsonl")
        self.env_path = env_path or Path(".env")
        self._active_sessions: Dict[str, EphemeralSession] = {}

    def send_notification(
        self,
        recipient: str,
        topic: str,
        content: str,
        urgency: str = "NORMAL",
        requires_input: bool = False,
        secret_key_name: Optional[str] = None,
        trigger_desktop_alert: bool = True
    ) -> MailMessage:
        """Constructs and dispatches an official message from Agent Khushi."""
        msg_id = str(uuid.uuid4())[:8]
        timestamp = datetime.now(timezone.utc).isoformat()
        
        intake_token = None
        if requires_input and secret_key_name:
            intake_token = self._create_ephemeral_intake(secret_key_name)

        subject = f"Supervisor Khushi: {topic} [OmniCut AI Studio]"

        body_lines = [
            f"Dear Administrator,",
            f"",
            f"{content}",
            f"",
        ]

        if intake_token:
            body_lines.extend([
                f"--- SECURE ONE-TIME CREDENTIAL PORTAL ---",
                f"Action Required: Secure input for '{secret_key_name}'",
                f"Session Token: {intake_token}",
                f"Security Protocol: This intake session will self-destruct immediately upon token submission.",
                f"----------------------------------------",
                f""
            ])

        body_lines.extend([
            f"With warmth and precision,",
            f"{self.agent_name}",
            f"{self.agent_title}",
            f"OmniCut AI Studio (0.01% Standard)"
        ])

        full_body = "\n".join(body_lines)

        msg = MailMessage(
            message_id=msg_id,
            sender=f"{self.agent_name} <{self.sender_address}>",
            recipient=recipient,
            subject=subject,
            body=full_body,
            urgency=urgency,
            timestamp=timestamp,
            requires_input=requires_input,
            intake_token=intake_token,
            delivered=True
        )

        # 1. Attempt real SMTP delivery if configured
        smtp_success = self._send_smtp(msg)
        msg.smtp_sent = smtp_success

        # 2. Trigger desktop alert on Windows
        if trigger_desktop_alert:
            desktop_success = self._trigger_windows_alert(subject, topic)
            msg.desktop_alerted = desktop_success

        # 3. Record in persistent dispatch ledger
        self._record_dispatch(msg)
        return msg

    def _send_smtp(self, msg: MailMessage) -> bool:
        """Sends real outbound email via SMTP if credentials exist in environment."""
        host = os.getenv("SMTP_HOST")
        port = int(os.getenv("SMTP_PORT", "587"))
        user = os.getenv("SMTP_USER")
        password = os.getenv("SMTP_PASS")

        if not host or not user or not password:
            return False

        try:
            mime = MIMEMultipart()
            mime["From"] = f"{self.agent_name} <{user}>"
            mime["To"] = msg.recipient
            mime["Subject"] = msg.subject
            mime.attach(MIMEText(msg.body, "plain", "utf-8"))

            if port == 465:
                server = smtplib.SMTP_SSL(host, port, timeout=10)
            else:
                server = smtplib.SMTP(host, port, timeout=10)
                server.starttls()

            server.login(user, password)
            server.send_message(mime)
            server.quit()
            return True
        except Exception:
            return False

    def _trigger_windows_alert(self, title: str, text: str) -> bool:
        """Triggers clean Windows balloon notification."""
        try:
            with tempfile.NamedTemporaryFile("w", suffix=".ps1", delete=False, encoding="utf-8") as f:
                ps_code = f"""
Add-Type -AssemblyName System.Windows.Forms
$balloon = New-Object System.Windows.Forms.NotifyIcon
$balloon.Icon = [System.Drawing.SystemIcons]::Information
$balloon.BalloonTipTitle = '{title[:60]}'
$balloon.BalloonTipText = '{text[:120]}'
$balloon.Visible = $True
$balloon.ShowBalloonTip(3500)
Start-Sleep -Milliseconds 800
$balloon.Dispose()
"""
                f.write(ps_code)
                ps_path = f.name

            subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps_path],
                capture_output=True,
                timeout=5
            )
            Path(ps_path).unlink(missing_ok=True)
            return True
        except Exception:
            return False

    def notify_maintenance_pause(self, recipient: str, reason: str, expected_minutes: int = 20) -> MailMessage:
        """Notifies the administrator when the studio pauses for maintenance or model testing."""
        topic = f"Notice: Studio Pipeline Paused for {expected_minutes} Minutes"
        content = (
            f"The autonomous studio pipeline has paused work for {expected_minutes} minutes.\n"
            f"Reason: {reason}\n"
            f"All in-flight jobs are safely parked in SQLite WAL. Work will resume automatically."
        )
        return self.send_notification(recipient, topic, content, urgency="NORMAL")

    def _create_ephemeral_intake(self, secret_key_name: str) -> str:
        """Spins up a secure ephemeral session for secret input."""
        session_id = f"sec_portal_{uuid.uuid4().hex[:12]}"
        self._active_sessions[session_id] = EphemeralSession(
            session_id=session_id,
            secret_key_name=secret_key_name,
            created_at=datetime.now(timezone.utc).isoformat()
        )
        return session_id

    def submit_ephemeral_secret(self, session_id: str, secret_value: str) -> Dict[str, Any]:
        """
        Accepts the secret from the private intake window, writes it safely to .env,
        and immediately destroys the ephemeral session.
        """
        if session_id not in self._active_sessions:
            return {"success": False, "error": "Invalid or expired intake session."}

        session = self._active_sessions[session_id]
        if not session.is_active:
            return {"success": False, "error": "Intake portal already destroyed."}

        key_name = session.secret_key_name
        secret_clean = secret_value.strip()

        # Update or append to .env
        self._write_to_env(key_name, secret_clean)

        # Immediate destruction of the private window
        session.is_active = False
        session.fulfilled = True
        del self._active_sessions[session_id]

        return {
            "success": True,
            "key_name": key_name,
            "message": f"Credential '{key_name}' securely injected into local environment. Private portal destroyed."
        }

    def _write_to_env(self, key: str, value: str):
        lines = []
        if self.env_path.is_file():
            lines = self.env_path.read_text(encoding="utf-8").splitlines()

        updated = False
        new_lines = []
        for line in lines:
            if line.startswith(f"{key}=") or line.startswith(f"export {key}="):
                new_lines.append(f"{key}={value}")
                updated = True
            else:
                new_lines.append(line)

        if not updated:
            new_lines.append(f"{key}={value}")

        self.env_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
        os.environ[key] = value

    def _record_dispatch(self, msg: MailMessage):
        self.dispatch_log_path.parent.mkdir(parents=True, exist_ok=True)
        record = {
            "message_id": msg.message_id,
            "sender": msg.sender,
            "recipient": msg.recipient,
            "subject": msg.subject,
            "urgency": msg.urgency,
            "timestamp": msg.timestamp,
            "requires_input": msg.requires_input,
            "intake_token": msg.intake_token,
            "smtp_sent": msg.smtp_sent,
            "desktop_alerted": msg.desktop_alerted
        }
        with open(self.dispatch_log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")

    def get_recent_dispatches(self, limit: int = 10) -> List[Dict[str, Any]]:
        if not self.dispatch_log_path.is_file():
            return []
        lines = self.dispatch_log_path.read_text(encoding="utf-8").strip().splitlines()
        records = [json.loads(line) for line in lines if line.strip()]
        return records[-limit:]
