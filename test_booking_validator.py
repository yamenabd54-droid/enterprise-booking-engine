import unittest
from datetime import date
from booking_validator import BookingRequest, ranges_overlap, render_confirmation_html


class TestBookingValidator(unittest.TestCase):
    def test_valid_booking_and_pg_daterange(self):
        req = BookingRequest(resource_id=101, customer_ref="CUST-2026-01", start_date=date(2026, 12, 20), end_date=date(2026, 12, 25))
        self.assertEqual(req.nights, 5)
        self.assertEqual(req.to_pg_daterange(), "[2026-12-20,2026-12-25)")

    def test_rejects_invalid_dates(self):
        req = BookingRequest(resource_id=101, customer_ref="CUST-2026-01", start_date=date(2026, 12, 25), end_date=date(2026, 12, 20))
        with self.assertRaises(ValueError):
            req.validate()

    def test_half_open_back_to_back_allowed(self):
        # Checkout on Dec 25 and next check-in on Dec 25 should NOT overlap
        self.assertFalse(ranges_overlap(date(2026, 12, 20), date(2026, 12, 25), date(2026, 12, 25), date(2026, 12, 28)))
        self.assertTrue(ranges_overlap(date(2026, 12, 20), date(2026, 12, 25), date(2026, 12, 24), date(2026, 12, 28)))

    def test_html_confirmation_escapes_xss(self):
        req = BookingRequest(resource_id=7, customer_ref="<script>alert(1)</script>", start_date=date(2026, 12, 20), end_date=date(2026, 12, 22))
        doc = render_confirmation_html(req, 42)
        self.assertNotIn("<script>", doc)
        self.assertIn("&lt;script&gt;", doc)


if __name__ == "__main__":
    unittest.main()
