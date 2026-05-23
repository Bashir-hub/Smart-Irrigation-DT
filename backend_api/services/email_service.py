"""
services/email_service.py

Email notification service using Gmail SMTP.
Sends irrigation alerts and status reports.

Events covered:
- Zone DRY alert
- Irrigation approved confirmation
- Irrigation rejected confirmation  
- Daily garden status summary
"""

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
from config import GMAIL_SENDER, GMAIL_APP_PASSWORD, GMAIL_RECEIVER


# ─────────────────────────────────────────────────────────────
# Core email sender
# ─────────────────────────────────────────────────────────────

def send_email(subject: str, html_body: str) -> bool:
    """
    Send an HTML email via Gmail SMTP.

    Parameters
    ----------
    subject  : email subject line
    html_body: HTML content of the email

    Returns
    -------
    bool: True if sent successfully, False otherwise
    """
    if not GMAIL_SENDER or not GMAIL_APP_PASSWORD:
        print("⚠️  Email not configured. Check GMAIL_SENDER and GMAIL_APP_PASSWORD in .env")
        return False

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"]    = GMAIL_SENDER
        msg["To"]      = GMAIL_RECEIVER

        # Attach HTML body
        msg.attach(MIMEText(html_body, "html"))

        # Connect and send
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_SENDER, GMAIL_APP_PASSWORD)
            server.sendmail(GMAIL_SENDER, GMAIL_RECEIVER, msg.as_string())

        print(f"📧 Email sent: {subject}")
        return True

    except Exception as e:
        print(f"❌ Email failed: {e}")
        return False


# ─────────────────────────────────────────────────────────────
# Email templates
# ─────────────────────────────────────────────────────────────

def _base_template(title: str, content: str, color: str = "#2ECC71") -> str:
    """Base HTML email template."""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body style="margin:0;padding:0;background:#0A0F0D;font-family:Arial,sans-serif;">
        <div style="max-width:600px;margin:0 auto;padding:20px;">

            <!-- Header -->
            <div style="background:#111A15;border-radius:12px;padding:24px;
                        border-left:4px solid {color};margin-bottom:16px;">
                <div style="display:flex;align-items:center;gap:12px;">
                    <span style="font-size:32px;">🌱</span>
                    <div>
                        <h1 style="margin:0;color:#F0FFF4;font-size:20px;
                                   letter-spacing:2px;">SMART IRRIGATION</h1>
                        <p style="margin:0;color:#7FA98A;font-size:12px;
                                  letter-spacing:1px;">Digital Twin System</p>
                    </div>
                </div>
            </div>

            <!-- Title -->
            <div style="background:#111A15;border-radius:12px;padding:20px;
                        margin-bottom:16px;text-align:center;">
                <h2 style="margin:0;color:{color};font-size:22px;
                           letter-spacing:1px;">{title}</h2>
                <p style="margin:8px 0 0;color:#7FA98A;font-size:12px;">
                    {datetime.now().strftime("%B %d, %Y at %I:%M %p")}
                </p>
            </div>

            <!-- Content -->
            <div style="background:#111A15;border-radius:12px;padding:20px;
                        margin-bottom:16px;">
                {content}
            </div>

            <!-- Footer -->
            <div style="text-align:center;padding:16px;">
                <p style="color:#3D5C47;font-size:11px;margin:0;letter-spacing:1px;">
                    Smart Irrigation Digital Twin System · Automated Alert
                </p>
            </div>

        </div>
    </body>
    </html>
    """


def _zone_row(zone: int, moisture: float, predicted: float,
              status: str, valve: float) -> str:
    """HTML row for a single zone."""
    status_colors = {
        "DRY": "#E74C3C",
        "OK":  "#2ECC71",
        "WET": "#3498DB",
    }
    color = status_colors.get(status, "#7FA98A")

    return f"""
    <div style="background:#1A2820;border-radius:8px;padding:16px;
                margin-bottom:8px;border-left:3px solid {color};">
        <div style="display:flex;justify-content:space-between;align-items:center;">
            <span style="color:#F0FFF4;font-weight:bold;font-size:15px;">
                Zone {zone}
            </span>
            <span style="background:{color}20;color:{color};padding:3px 10px;
                         border-radius:20px;font-size:11px;font-weight:bold;
                         letter-spacing:1px;">
                {status}
            </span>
        </div>
        <div style="display:flex;gap:24px;margin-top:10px;">
            <div>
                <p style="margin:0;color:#7FA98A;font-size:10px;
                          letter-spacing:1px;">CURRENT</p>
                <p style="margin:4px 0 0;color:#F0FFF4;font-size:16px;
                          font-weight:bold;">{moisture:.1f}%</p>
            </div>
            <div>
                <p style="margin:0;color:#7FA98A;font-size:10px;
                          letter-spacing:1px;">PREDICTED</p>
                <p style="margin:4px 0 0;color:{color};font-size:16px;
                          font-weight:bold;">{predicted:.1f}%</p>
            </div>
            <div>
                <p style="margin:0;color:#7FA98A;font-size:10px;
                          letter-spacing:1px;">VALVE</p>
                <p style="margin:4px 0 0;color:#F39C12;font-size:16px;
                          font-weight:bold;">{valve:.1f}%</p>
            </div>
        </div>
    </div>
    """


# ─────────────────────────────────────────────────────────────
# 1. DRY Zone Alert
# ─────────────────────────────────────────────────────────────

def send_dry_zone_alert(zones: list[dict]) -> bool:
    """
    Send alert when one or more zones are DRY.

    Parameters
    ----------
    zones : list of zone decision dicts from RL agent
    """
    dry_zones = [z for z in zones if z["status"] == "DRY"]
    if not dry_zones:
        return False

    zone_numbers = [str(z["zone"]) for z in dry_zones]
    subject = f"🚨 Irrigation Alert — Zone{'s' if len(dry_zones) > 1 else ''} {', '.join(zone_numbers)} Need Water"

    zones_html = "".join([
        _zone_row(
            z["zone"],
            z["current_moisture_pct"],
            z["predicted_moisture_pct"],
            z["status"],
            z["valve_opening_pct"],
        )
        for z in zones
    ])

    content = f"""
        <p style="color:#F0FFF4;font-size:15px;margin:0 0 16px;">
            The RL agent has detected that
            <strong style="color:#E74C3C;">
                {len(dry_zones)} zone{'s' if len(dry_zones) > 1 else ''}
            </strong>
            need irrigation. Please open the app to approve or reject.
        </p>

        <p style="color:#7FA98A;font-size:12px;letter-spacing:1px;
                  margin:0 0 12px;">ZONE STATUS</p>

        {zones_html}

        <div style="background:#1A2820;border-radius:8px;padding:16px;
                    margin-top:16px;text-align:center;">
            <p style="color:#7FA98A;font-size:13px;margin:0;">
                Open the Smart Irrigation app to approve or reject irrigation.
            </p>
        </div>
    """

    return send_email(
        subject=subject,
        html_body=_base_template("🚨 Irrigation Alert", content, "#E74C3C"),
    )


# ─────────────────────────────────────────────────────────────
# 2. Irrigation Approved Confirmation
# ─────────────────────────────────────────────────────────────

def send_approval_confirmation(approved_zones: list[dict]) -> bool:
    """
    Send confirmation when irrigation is approved.

    Parameters
    ----------
    approved_zones : list of approved zone dicts
    """
    if not approved_zones:
        return False

    zone_numbers = [str(z["zone"]) for z in approved_zones]
    subject = f"✅ Irrigation Approved — Zone{'s' if len(approved_zones) > 1 else ''} {', '.join(zone_numbers)}"

    zones_html = "".join([
        f"""
        <div style="background:#1A2820;border-radius:8px;padding:16px;
                    margin-bottom:8px;border-left:3px solid #27AE60;">
            <div style="display:flex;justify-content:space-between;">
                <span style="color:#F0FFF4;font-weight:bold;">Zone {z['zone']}</span>
                <span style="color:#27AE60;font-weight:bold;">
                    Valve: {z['valve_opening_pct']:.1f}%
                </span>
            </div>
            <p style="color:#7FA98A;font-size:13px;margin:8px 0 0;">
                Moisture: {z['current_moisture_pct']:.1f}% →
                Target: {z['target_moisture_pct']:.1f}%
            </p>
        </div>
        """
        for z in approved_zones
    ])

    content = f"""
        <p style="color:#F0FFF4;font-size:15px;margin:0 0 16px;">
            Irrigation has been <strong style="color:#27AE60;">approved</strong>
            for {len(approved_zones)} zone{'s' if len(approved_zones) > 1 else ''}.
            Valve commands have been sent to the ESP32.
        </p>

        <p style="color:#7FA98A;font-size:12px;letter-spacing:1px;
                  margin:0 0 12px;">APPROVED ZONES</p>

        {zones_html}
    """

    return send_email(
        subject=subject,
        html_body=_base_template("✅ Irrigation Approved", content, "#27AE60"),
    )


# ─────────────────────────────────────────────────────────────
# 3. Irrigation Rejected Confirmation
# ─────────────────────────────────────────────────────────────

def send_rejection_confirmation(rejected_zones: list[dict]) -> bool:
    """Send confirmation when irrigation is rejected."""
    if not rejected_zones:
        return False

    zone_numbers = [str(z["zone"]) for z in rejected_zones]
    subject = f"❌ Irrigation Rejected — Zone{'s' if len(rejected_zones) > 1 else ''} {', '.join(zone_numbers)}"

    zones_html = "".join([
        f"""
        <div style="background:#1A2820;border-radius:8px;padding:16px;
                    margin-bottom:8px;border-left:3px solid #E74C3C;">
            <span style="color:#F0FFF4;font-weight:bold;">Zone {z['zone']}</span>
            <p style="color:#7FA98A;font-size:13px;margin:8px 0 0;">
                Current moisture: {z['current_moisture_pct']:.1f}%
            </p>
        </div>
        """
        for z in rejected_zones
    ])

    content = f"""
        <p style="color:#F0FFF4;font-size:15px;margin:0 0 16px;">
            Irrigation has been <strong style="color:#E74C3C;">rejected</strong>
            for {len(rejected_zones)} zone{'s' if len(rejected_zones) > 1 else ''}.
            No valve commands were sent.
        </p>

        <p style="color:#7FA98A;font-size:12px;letter-spacing:1px;
                  margin:0 0 12px;">REJECTED ZONES</p>

        {zones_html}
    """

    return send_email(
        subject=subject,
        html_body=_base_template("❌ Irrigation Rejected", content, "#E74C3C"),
    )


# ─────────────────────────────────────────────────────────────
# 4. Daily Garden Status Summary
# ─────────────────────────────────────────────────────────────

def send_daily_summary(zones: list[dict], sensor: dict) -> bool:
    """
    Send daily garden status summary email.

    Parameters
    ----------
    zones  : list of zone decision dicts
    sensor : latest sensor reading dict
    """
    subject = f"📊 Daily Garden Report — {datetime.now().strftime('%B %d, %Y')}"

    dry_count = sum(1 for z in zones if z["status"] == "DRY")
    ok_count  = sum(1 for z in zones if z["status"] == "OK")
    wet_count = sum(1 for z in zones if z["status"] == "WET")

    zones_html = "".join([
        _zone_row(
            z["zone"],
            z["current_moisture_pct"],
            z["predicted_moisture_pct"],
            z["status"],
            z["valve_opening_pct"],
        )
        for z in zones
    ])

    content = f"""
        <!-- Summary stats -->
        <div style="display:flex;gap:8px;margin-bottom:16px;">
            <div style="flex:1;background:#1A2820;border-radius:8px;
                        padding:16px;text-align:center;">
                <p style="margin:0;color:#E74C3C;font-size:24px;
                          font-weight:bold;">{dry_count}</p>
                <p style="margin:4px 0 0;color:#7FA98A;font-size:11px;
                          letter-spacing:1px;">DRY</p>
            </div>
            <div style="flex:1;background:#1A2820;border-radius:8px;
                        padding:16px;text-align:center;">
                <p style="margin:0;color:#2ECC71;font-size:24px;
                          font-weight:bold;">{ok_count}</p>
                <p style="margin:4px 0 0;color:#7FA98A;font-size:11px;
                          letter-spacing:1px;">OK</p>
            </div>
            <div style="flex:1;background:#1A2820;border-radius:8px;
                        padding:16px;text-align:center;">
                <p style="margin:0;color:#3498DB;font-size:24px;
                          font-weight:bold;">{wet_count}</p>
                <p style="margin:4px 0 0;color:#7FA98A;font-size:11px;
                          letter-spacing:1px;">WET</p>
            </div>
        </div>

        <!-- Climate -->
        <div style="background:#1A2820;border-radius:8px;padding:16px;
                    margin-bottom:16px;">
            <p style="color:#7FA98A;font-size:12px;letter-spacing:1px;
                      margin:0 0 12px;">CLIMATE CONDITIONS</p>
            <div style="display:flex;gap:16px;">
                <div>
                    <p style="margin:0;color:#7FA98A;font-size:10px;">TEMPERATURE</p>
                    <p style="margin:4px 0 0;color:#F0FFF4;font-size:16px;
                              font-weight:bold;">
                        {sensor.get('temperature', sensor.get('air_temperature', 0)):.1f}°C
                    </p>
                </div>
                <div>
                    <p style="margin:0;color:#7FA98A;font-size:10px;">HUMIDITY</p>
                    <p style="margin:4px 0 0;color:#F0FFF4;font-size:16px;
                              font-weight:bold;">{sensor.get('humidity', 0):.1f}%</p>
                </div>
                <div>
                    <p style="margin:0;color:#7FA98A;font-size:10px;">DEW POINT</p>
                    <p style="margin:4px 0 0;color:#F0FFF4;font-size:16px;
                              font-weight:bold;">{sensor.get('dew_point', 0):.1f}°C</p>
                </div>
            </div>
        </div>

        <!-- Zone details -->
        <p style="color:#7FA98A;font-size:12px;letter-spacing:1px;
                  margin:0 0 12px;">ZONE BY ZONE STATUS</p>
        {zones_html}
    """

    return send_email(
        subject=subject,
        html_body=_base_template("📊 Daily Garden Report", content, "#2ECC71"),
    )
