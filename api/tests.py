from unittest.mock import patch
from uuid import uuid4

from rest_framework.test import APITestCase


class SiteRecordTests(APITestCase):
    def setUp(self) -> None:
        self.site = uuid4()
        self.url = f"/sites/{self.site}/records/"
        self.record = {
            "timestamp": "2026-01-01T00:00:00Z",
            **{
                "charger": "first",
                "departure": "2026-01-01T02:00:00Z",
                "required_kwh": 3,
                "max_kw": 4,
            },
        }

    def test_record_uses_site_from_url(self) -> None:
        with patch("api.views.authorize_site_access"):
            response = self.client.post(
                self.url, dict(self.record, site=str(uuid4())), format="json"
            )
            self.assertEqual(response.status_code, 201, response.data)
            self.assertEqual(response.json()["site"], str(self.site))
            self.assertEqual(self.client.get(self.url).json(), [response.json()])

    def test_rejects_misaligned_timestamp(self) -> None:
        with patch("api.views.authorize_site_access"):
            response = self.client.post(
                self.url,
                dict(self.record, timestamp="2026-01-01T00:01:00Z"),
                format="json",
            )
            self.assertEqual(response.status_code, 400)
            self.assertIn("Use quarter-hour intervals", str(response.data))
