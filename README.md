# Enterprise Zero-Double-Booking Engine (`PostgreSQL` + `n8n` + `Gotenberg PDF` + `Ollama`)

Production blueprint for **rental, hospitality, and property-management automation** engineered to make double bookings mathematically impossible at the database layer.

## Architecture

1. **Database-Level Conflict Lock (`schema.sql`):** Uses PostgreSQL `btree_gist` with `EXCLUDE USING gist (resource_id WITH =, date_range WITH &&) WHERE (status <> 'cancelled')` so concurrent webhook requests can never create overlapping reservations, while allowing clean back-to-back check-out/check-in on the same day (`[start, end)`).
2. **Auditability (`booking_audit_log`):** Records every creation, cancellation, and actor in structured `JSONB`.
3. **Validation & PDF Generation (`booking_validator.py`):** Validates dates, formats PostgreSQL `DATERANGE` literals, and renders XSS-safe HTML confirmations for **Gotenberg** HTML-to-PDF conversion.
4. **Self-Hosted Stack (`docker-compose.yml`):** Ready-to-run `PostgreSQL 16` + `Gotenberg 8` + `n8n` stack bound strictly to `127.0.0.1` for DSGVO-compliant local or VPS deployment.

## Quick Test

```bash
python -m unittest test_booking_validator.py -v
```

## Author

**Mohamad Yamen Abdullah** — AI Solutions Engineer (`n8n`, `PostgreSQL`, `Ollama`, `Python`) · Stuttgart, Germany  
- Portfolio: https://lab-kortex.netlify.app/
- LinkedIn: https://www.linkedin.com/in/mohamad-yamen-abdullah-393909370/
