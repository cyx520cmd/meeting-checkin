from __future__ import annotations

import base64
import io
from typing import Any

import qrcode


def make_qr_data_uri(text: str, box_size: int = 8, border: int = 2) -> str:
    """
    Return a data URI for embedding QR image into HTML.
    """
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=box_size,
        border=border,
    )
    qr.add_data(text)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    # qrcode uses PIL image internally; save to PNG bytes
    img.save(buf, format="PNG")
    data = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{data}"

