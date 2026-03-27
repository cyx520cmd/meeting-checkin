from __future__ import annotations

import csv
import io
import os
import secrets
import socket
from urllib.parse import urlsplit, urlunsplit

from flask import Flask, redirect, render_template, request, send_file, url_for

from db import create_meeting, get_meeting_by_token, init_db, list_checkins, upsert_checkin
from qr import make_qr_data_uri


def detect_lan_ip() -> str:
    """Best-effort local LAN IP detection."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        sock.close()


def resolve_base_url(host_url: str) -> str:
    """
    Resolve a shareable base URL for QR links.
    Priority:
    1) APP_BASE_URL env if provided
    2) If current host is localhost/127.0.0.1, replace with LAN IP
    3) Otherwise use current host_url
    """
    env_base = (os.getenv("APP_BASE_URL") or "").strip()
    if env_base:
        return env_base.rstrip("/")

    parts = urlsplit(host_url.rstrip("/"))
    host = parts.hostname or ""
    port = parts.port
    if host in {"127.0.0.1", "localhost"}:
        lan_ip = detect_lan_ip()
        netloc = f"{lan_ip}:{port}" if port else lan_ip
        return urlunsplit((parts.scheme, netloc, "", "", ""))
    return host_url.rstrip("/")


def create_app() -> Flask:
    app = Flask(__name__, template_folder="templates")

    @app.before_request
    def _ensure_db():
        init_db()

    @app.get("/")
    def home():
        return render_template("index.html")

    @app.post("/create")
    def create():
        meeting_name = (request.form.get("meeting_name") or "").strip()
        if not meeting_name:
            return render_template("index.html", error="请输入会议名称。"), 400

        token = secrets.token_urlsafe(16)
        meeting_id = create_meeting(token=token, meeting_name=meeting_name)

        # Build shareable absolute URLs for QR scanning.
        base = resolve_base_url(request.host_url)
        participant_link = f"{base}/m/{token}"
        admin_link = f"{base}/admin/{token}"
        qr_data_uri = make_qr_data_uri(participant_link)

        return render_template(
            "created.html",
            meeting_name=meeting_name,
            token=token,
            participant_link=participant_link,
            admin_link=admin_link,
            qr_data_uri=qr_data_uri,
            meeting_id=meeting_id,
        )

    @app.get("/m/<token>")
    def meeting_page(token: str):
        meeting = get_meeting_by_token(token)
        if not meeting:
            return render_template("error.html", error="会议不存在或已无效。"), 404
        return render_template("meeting.html", meeting_name=meeting["meeting_name"], token=token)

    @app.post("/m/<token>/checkin")
    def do_checkin(token: str):
        meeting = get_meeting_by_token(token)
        if not meeting:
            return render_template("error.html", error="会议不存在或已无效。"), 404

        attendee_name = (request.form.get("attendee_name") or "").strip()
        if not attendee_name:
            return render_template("meeting.html", meeting_name=meeting["meeting_name"], token=token, error="请填写姓名。"), 400

        upsert_checkin(meeting_id=int(meeting["id"]), attendee_name=attendee_name)
        return redirect(url_for("meeting_page", token=token))

    @app.get("/admin/<token>")
    def admin_page(token: str):
        meeting = get_meeting_by_token(token)
        if not meeting:
            return render_template("error.html", error="会议不存在或已无效。"), 404

        meeting_id = int(meeting["id"])
        rows = list_checkins(meeting_id)
        return render_template(
            "admin.html",
            meeting_name=meeting["meeting_name"],
            token=token,
            checkin_rows=rows,
            count=len(rows),
        )

    @app.get("/admin/<token>/export")
    def export_csv(token: str):
        meeting = get_meeting_by_token(token)
        if not meeting:
            return render_template("error.html", error="会议不存在或已无效。"), 404

        meeting_id = int(meeting["id"])
        rows = list_checkins(meeting_id)

        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["attendee_name", "checkin_time"])
        for r in rows:
            writer.writerow([r["attendee_name"], r["checkin_time"]])

        filename = f"签到名单_{meeting['meeting_name']}_{token}.csv"
        data = buf.getvalue().encode("utf-8-sig")
        return send_file(
            io.BytesIO(data),
            as_attachment=True,
            download_name=filename,
            mimetype="text/csv",
        )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

