
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from .models import Barangay, Zone, WaterReport


User = get_user_model()


class WaterReportHardeningTests(TestCase):

    def setUp(self):
        # Create a test Barangay
        self.barangay = Barangay.objects.create(
            name="Test Barangay",
            municipality="Talisay City",
            province="Cebu",
        )

        # Create a test Zone
        self.zone = Zone.objects.create(
            barangay=self.barangay,
            zone_name="Test Zone 1",
            is_active=True,
        )

        # Create the first Resident
        self.resident = User.objects.create_user(
            username="resident_test",
            password="TestPassword123!",
            email="resident@example.com",
            full_name="Test Resident",
            role=User.Role.RESIDENT,
        )

        self.resident.selected_zone = self.zone
        self.resident.save()

        # Create another Resident
        self.other_resident = User.objects.create_user(
            username="other_resident",
            password="TestPassword123!",
            email="other@example.com",
            full_name="Other Resident",
            role=User.Role.RESIDENT,
        )

        self.other_resident.selected_zone = self.zone
        self.other_resident.save()

        # Create a Zone Manager
        self.manager = User.objects.create_user(
            username="manager_test",
            password="TestPassword123!",
            email="manager@example.com",
            full_name="Test Manager",
            role=User.Role.ZONE_MANAGER,
        )

        # URLs
        self.submit_url = reverse("submit_water_report")
        self.resident_dashboard_url = reverse("resident_dashboard")
        self.manager_dashboard_url = reverse("manager_dashboard")

    def create_report(self, user=None):
        """Helper method for creating a test water report."""

        if user is None:
            user = self.resident

        return WaterReport.objects.create(
            user=user,
            zone=self.zone,
            status=WaterReport.Status.STRONG,
            remarks="Test water report",
        )

    # =========================================
    # TEST 1: VALID WATER REPORT SUBMISSION
    # =========================================

    def test_valid_water_report_submission(self):
        self.client.force_login(self.resident)

        response = self.client.post(
            self.submit_url,
            {
                "status": WaterReport.Status.STRONG,
                "remarks": "Water supply is strong.",
            },
        )

        self.assertEqual(response.status_code, 302)

        report = WaterReport.objects.get()

        self.assertEqual(report.user, self.resident)
        self.assertEqual(report.zone, self.zone)
        self.assertEqual(
            report.status,
            WaterReport.Status.STRONG,
        )

    # =========================================
    # TEST 2: INVALID WATER REPORT SUBMISSION
    # =========================================

    def test_invalid_water_report_submission(self):
        self.client.force_login(self.resident)

        response = self.client.post(
            self.submit_url,
            {
                "status": "INVALID_STATUS",
                "remarks": "Invalid report test",
            },
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            WaterReport.objects.count(),
            0,
        )

        self.assertIn(
            "Select a valid choice.",
             response.context["form"].errors["status"][0],
        )

    # =========================================
    # TEST 3: LOGIN REQUIRED FOR RESIDENT DASHBOARD
    # =========================================

    def test_unauthenticated_user_cannot_access_resident_dashboard(self):
        response = self.client.get(
            self.resident_dashboard_url
        )

        self.assertEqual(response.status_code, 302)

        self.assertIn(
            reverse("login"),
            response.url,
        )

    # =========================================
    # TEST 4: MANAGER CANNOT ACCESS RESIDENT DASHBOARD
    # =========================================

    def test_manager_cannot_access_resident_dashboard(self):
        self.client.force_login(self.manager)

        response = self.client.get(
            self.resident_dashboard_url
        )

        self.assertEqual(response.status_code, 403)

    # =========================================
    # TEST 5: RESIDENT CANNOT ACCESS MANAGER DASHBOARD
    # =========================================

    def test_resident_cannot_access_manager_dashboard(self):
        self.client.force_login(self.resident)

        response = self.client.get(
            self.manager_dashboard_url
        )

        self.assertEqual(response.status_code, 403)

    # =========================================
    # TEST 6: RESIDENT CANNOT EDIT ANOTHER USER'S REPORT
    # =========================================

    def test_resident_cannot_edit_another_users_report(self):
        report = self.create_report(
            user=self.other_resident
        )

        self.client.force_login(self.resident)

        response = self.client.get(
            reverse(
                "edit_water_report",
                args=[report.id],
            )
        )

        self.assertEqual(response.status_code, 404)

    # =========================================
    # TEST 7: RESIDENT CANNOT DELETE ANOTHER USER'S REPORT
    # =========================================

    def test_resident_cannot_delete_another_users_report(self):
        report = self.create_report(
            user=self.other_resident
        )

        self.client.force_login(self.resident)

        response = self.client.post(
            reverse(
                "delete_water_report",
                args=[report.id],
            )
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            WaterReport.objects.filter(
                id=report.id
            ).exists()
        )

    # =========================================
    # TEST 8: INVALID REPORT ID RETURNS 404
    # =========================================

    def test_invalid_report_id_returns_404(self):
        self.client.force_login(self.resident)

        response = self.client.get(
            reverse(
                "edit_water_report",
                args=[999999],
            )
        )

        self.assertEqual(response.status_code, 404)

    # =========================================
    # TEST 9: DELETE DOES NOT ACCEPT GET REQUESTS
    # =========================================

    def test_delete_report_rejects_get_request(self):
        report = self.create_report(
            user=self.resident
        )

        self.client.force_login(self.resident)

        response = self.client.get(
            reverse(
                "delete_water_report",
                args=[report.id],
            )
        )

        self.assertEqual(response.status_code, 405)

        self.assertTrue(
            WaterReport.objects.filter(
                id=report.id
            ).exists()
        )
