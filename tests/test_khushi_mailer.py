import tempfile
from pathlib import Path
from omnicut.core.khushi_mailer import KhushiMailer

def test_khushi_notification_dispatch():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        log_file = Path(td) / "dispatches.jsonl"
        env_file = Path(td) / ".env.test"
        mailer = KhushiMailer(dispatch_log_path=log_file, env_path=env_file)

        msg = mailer.send_notification(
            recipient="administrator@studio.local",
            topic="Daily Operations Briefing",
            content="All 15 departments operating at peak 0.01% quality.",
            urgency="NORMAL"
        )

        assert "Khushi" in msg.sender
        assert "Supervisor Khushi" in msg.subject
        assert msg.delivered is True

        recent = mailer.get_recent_dispatches()
        assert len(recent) == 1
        assert recent[0]["subject"] == msg.subject

def test_khushi_maintenance_pause():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        log_file = Path(td) / "dispatches.jsonl"
        mailer = KhushiMailer(dispatch_log_path=log_file)

        msg = mailer.notify_maintenance_pause(
            recipient="admin@omnicut.studio",
            reason="Upgrading Whisper model weights",
            expected_minutes=20
        )
        assert "Paused for 20 Minutes" in msg.subject
        assert "Whisper model" in msg.body

def test_khushi_ephemeral_credential_intake_and_destruction():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        log_file = Path(td) / "dispatches.jsonl"
        env_file = Path(td) / ".env.test"
        mailer = KhushiMailer(dispatch_log_path=log_file, env_path=env_file)

        # 1. Request secret input
        msg = mailer.send_notification(
            recipient="admin@omnicut.studio",
            topic="Missing Token Alert",
            content="Instagram Token expired. Please provide updated token.",
            requires_input=True,
            secret_key_name="INSTAGRAM_ACCESS_TOKEN"
        )
        token = msg.intake_token
        assert token is not None
        assert token in mailer._active_sessions

        # 2. Submit secret into ephemeral portal
        submission = mailer.submit_ephemeral_secret(token, "EAABw_secret_test_token_12345")
        assert submission["success"] is True
        assert submission["key_name"] == "INSTAGRAM_ACCESS_TOKEN"

        # 3. Verify ephemeral session was destroyed
        assert token not in mailer._active_sessions
        env_content = env_file.read_text(encoding="utf-8")
        assert "INSTAGRAM_ACCESS_TOKEN=EAABw_secret_test_token_12345" in env_content

        # 4. Attempt reuse should be blocked
        reuse = mailer.submit_ephemeral_secret(token, "attack_token")
        assert reuse["success"] is False
