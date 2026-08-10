import tempfile
import unittest
from io import BytesIO
from pathlib import Path

from openpyxl import load_workbook
from gluc_flow import create_app
from werkzeug.middleware.dispatcher import DispatcherMiddleware
from werkzeug.test import Client
from werkzeug.wrappers import Response


class GlucoFlowTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "test-secret",
            "DATABASE": str(Path(self.temp_dir.name) / "test.sqlite3"),
        })
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def csrf(self):
        with self.client.session_transaction() as session:
            return session.get("csrf_token")

    def setup_and_login(self):
        self.client.get("/auth/setup")
        self.client.post("/auth/setup", data={
            "csrf_token": self.csrf(), "display_name": "測試者",
            "username": "tester", "password": "password123",
        })
        self.client.get("/auth/login")
        return self.client.post("/auth/login", data={
            "csrf_token": self.csrf(), "username": "tester", "password": "password123"
        })

    def test_first_visit_redirects_to_setup(self):
        response = self.client.get("/", follow_redirects=True)
        self.assertIn("建立第一個使用者", response.get_data(as_text=True))

    def test_login_and_save_record(self):
        self.setup_and_login()
        self.client.get("/records/2026-08-08")
        response = self.client.post("/records/2026-08-08", data={
            "csrf_token": self.csrf(), "fasting_glucose": "5.1",
            "breakfast_time": "07:30", "breakfast_food": "蛋與吐司",
            "breakfast_glucose": "7.9", "notes": "測試"
        }, follow_redirects=True)
        html = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn("紀錄已儲存", html)
        self.assertIn("蛋與吐司", html)
        self.assertIn('glucose normal">5.10', html)
        self.assertIn('glucose high">7.90', html)

    def test_csrf_is_required(self):
        self.client.get("/auth/setup")
        response = self.client.post("/auth/setup", data={"display_name": "x"})
        self.assertEqual(response.status_code, 400)

    def test_subpath_mount_keeps_url_prefix(self):
        mounted = DispatcherMiddleware(Response("Not Found", status=404), {"/gluco": self.app})
        response = Client(mounted, Response).get("/gluco/auth/setup")
        html = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn('/gluco/static/css/site.css', html)
        self.assertIn('action="/gluco/language/vi"', html)
        self.assertIn('name="next" value="/gluco/auth/setup"', html)

    def test_language_switches_between_chinese_vietnamese_and_english(self):
        self.client.get("/auth/setup")
        for code, expected in (("vi", "Tạo người dùng đầu tiên"), ("en", "Create the first user"), ("zh", "建立第一個使用者")):
            response = self.client.post(
                f"/language/{code}",
                data={"csrf_token": self.csrf(), "next": "/auth/setup"},
                follow_redirects=True,
            )
            self.assertIn(expected, response.get_data(as_text=True))

    def test_excel_export_and_chart(self):
        self.setup_and_login()
        self.client.get("/records/2026-08-08")
        self.client.post("/records/2026-08-08", data={
            "csrf_token": self.csrf(), "fasting_glucose": "5.0",
            "breakfast_glucose": "7.2", "lunch_glucose": "8.1",
        })
        dashboard = self.client.get("/?month=2026-08").get_data(as_text=True)
        self.assertIn("本月血糖趨勢", dashboard)
        self.assertIn("<polyline", dashboard)
        response = self.client.get("/export.xlsx?month=2026-08")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data.startswith(b"PK"))
        self.assertIn("glucoflow-2026-08.xlsx", response.headers["Content-Disposition"])

    def test_partial_record_can_be_reopened_and_completed_later(self):
        self.setup_and_login()
        self.client.get("/records/2026-08-08")
        self.client.post("/records/2026-08-08", data={
            "csrf_token": self.csrf(), "fasting_glucose": "4.9",
        })

        reopened = self.client.get("/records/2026-08-08")
        self.assertEqual(reopened.status_code, 200)
        self.assertIn('name="fasting_glucose" value="4.90"', reopened.get_data(as_text=True))

        self.client.post("/records/2026-08-08", data={
            "csrf_token": self.csrf(), "breakfast_time": "07:30",
            "breakfast_food": "早餐", "breakfast_glucose": "7.1",
        })
        completed = self.client.get("/records/2026-08-08").get_data(as_text=True)
        self.assertIn('name="fasting_glucose" value="4.90"', completed)
        self.assertIn('name="breakfast_glucose" value="7.10"', completed)
        self.assertIn('value="早餐"', completed)
    def test_mg_dl_unit_is_remembered_and_used_for_export(self):
        self.setup_and_login()
        self.client.get("/records/2026-08-08")
        response = self.client.post("/records/2026-08-08", data={
            "csrf_token": self.csrf(), "input_glucose_unit": "mg/dL",
            "fasting_glucose": "92.34", "breakfast_glucose": "140.56",
        }, follow_redirects=True)
        html = response.get_data(as_text=True)
        self.assertIn("mg/dL", html)
        self.assertIn('glucose high">5.13', html)

        reopened = self.client.get("/records/2026-08-08").get_data(as_text=True)
        self.assertIn('value="mg/dL" selected', reopened)
        self.assertIn('name="fasting_glucose" value="92.34"', reopened)

        self.client.get("/?month=2026-08")
        self.client.post("/display-unit", data={
            "csrf_token": self.csrf(), "display_glucose_unit": "mmol/L",
            "next": "/?month=2026-08",
        })
        dashboard = self.client.get("/?month=2026-08").get_data(as_text=True)
        self.assertIn('name="display_glucose_unit"', dashboard)
        self.assertIn('glucose high">5.13', dashboard)

        exported = self.client.get("/export.xlsx?month=2026-08")
        workbook = load_workbook(BytesIO(exported.data))
        sheet = workbook.active
        self.assertIn("mmol/L", sheet.cell(3, 2).value)
        self.assertEqual(sheet.cell(4, 2).value, 5.13)
        self.assertEqual(sheet.cell(4, 5).value, 7.81)
        self.assertEqual(sheet.cell(4, 2).number_format, "0.00")


if __name__ == "__main__":
    unittest.main()
