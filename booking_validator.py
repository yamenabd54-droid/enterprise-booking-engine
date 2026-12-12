"""
Enterprise Booking Engine — Date-Range Validator & Confirmation Template Generator.
Zero external dependencies (Python 3.10+ stdlib). Designed to sit behind n8n / WhatsApp / Webhooks
before committing to PostgreSQL (`EXCLUDE USING gist`) and rendering PDFs via Gotenberg.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import html


@dataclass(frozen=True)
class BookingRequest:
    resource_id: int
    customer_ref: str
    start_date: date
    end_date: date
    notes: str = ""

    def validate(self) -> None:
        if self.resource_id <= 0:
            raise ValueError("resource_id must be a positive integer.")
        if not self.customer_ref.strip():
            raise ValueError("customer_ref must not be empty.")
        if self.end_date <= self.start_date:
            raise ValueError("end_date must be strictly after start_date.")

    @property
    def nights(self) -> int:
        return (self.end_date - self.start_date).days

    def to_pg_daterange(self) -> str:
        """Return half-open PostgreSQL DATERANGE literal '[YYYY-MM-DD,YYYY-MM-DD)'."""
        self.validate()
        return f"[{self.start_date.isoformat()},{self.end_date.isoformat()})"


def ranges_overlap(a_start: date, a_end: date, b_start: date, b_end: date) -> bool:
    """Half-open interval overlap check matching PostgreSQL '[start, end)' semantics."""
    return a_start < b_end and b_start < a_end


def render_confirmation_html(req: BookingRequest, booking_id: int) -> str:
    """Render sanitized HTML ready for Gotenberg Chromium HTML-to-PDF conversion."""
    req.validate()
    safe_ref = html.escape(req.customer_ref.strip())
    safe_notes = html.escape(req.notes.strip() or "None")
    return f"""<!DOCTYPE html>
<html lang="de">
<head><meta charset="utf-8"><title>Buchungsbestätigung #{booking_id}</title></head>
<body style="font-family:Segoe UI,Arial,sans-serif;max-width:640px;margin:40px auto;color:#111;">
  <h1>Buchungsbestätigung #{booking_id}</h1>
  <p><strong>Kundenreferenz:</strong> {safe_ref}</p>
  <p><strong>Objekt-ID:</strong> {req.resource_id}</p>
  <p><strong>Zeitraum:</strong> {req.start_date.isoformat()} bis {req.end_date.isoformat()} ({req.nights} Nächte)</p>
  <p><strong>Hinweise:</strong> {safe_notes}</p>
  <hr><small>DSGVO-konform generiert via Enterprise Booking Engine + Gotenberg PDF</small>
</body>
</html>"""
