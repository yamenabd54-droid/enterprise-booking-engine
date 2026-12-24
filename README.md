# Booking Engine without Double Bookings (`PostgreSQL` + `n8n` + `Gotenberg PDF`): Learning Project

> **Portfolio / learning project.** Built and tested on my own machine. It is not used in production and has not been reviewed by a security or legal expert.

A small demo backend for **rental and hospitality bookings**, built to learn how to stop double bookings. The database itself refuses overlapping bookings, so two requests at the same time cannot book the same room.

## Architecture

1. **Database-Level Conflict Lock (`schema.sql`):** Uses PostgreSQL `btree_gist` with `EXCLUDE USING gist (resource_id WITH =, date_range WITH &&) WHERE (status <> 'cancelled')` so overlapping reservations are rejected by the database, while allowing clean back-to-back check-out/check-in on the same day (`[start, end)`).
2. **Auditability (`booking_audit_log`):** Records every creation, cancellation, and actor in structured `JSONB`.
3. **Validation & PDF Generation (`booking_validator.py`):** Validates dates, formats PostgreSQL `DATERANGE` literals, and renders XSS-safe HTML confirmations for **Gotenberg** HTML-to-PDF conversion.
4. **Self-Hosted Stack (`docker-compose.yml`):** `PostgreSQL 16` + `Gotenberg 8` + `n8n` stack bound to `127.0.0.1` for local use.

## Quick Test

```bash
python -m unittest test_booking_validator.py -v
```

## Author

**Mohamad Yamen Abdullah**: Junior AI Automation Developer (self-taught, trained chef IHK) · Stuttgart, Germany  
- Portfolio: https://lab-kortex.netlify.app/
- LinkedIn: https://www.linkedin.com/in/mohamad-yamen-abdullah-393909370/

## Limitations
- The unit tests cover the Python validator; the database constraint is tested by hand, not in CI.
- No n8n workflow is included yet, only the database, the validator and the Docker stack.

## What I learned
- PostgreSQL exclusion constraints (`btree_gist`, `daterange`) to prevent overlaps in the database instead of in code.
- Escaping HTML before turning it into a PDF (XSS safety).
- Running several services with Docker Compose.
