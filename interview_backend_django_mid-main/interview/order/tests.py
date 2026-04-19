from django.test import TestCase
from rest_framework.test import APIClient

from interview.inventory.models import Inventory, InventoryLanguage, InventoryType
from interview.order.models import Order, OrderTag


class DeactivateOrderViewTest(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.inventory_type = InventoryType.objects.create(name="Movie")

        self.language = InventoryLanguage.objects.create(name="English")

        self.inventory = Inventory.objects.create(
            name="Test Movie",
            type=self.inventory_type,
            language=self.language,
            metadata={"year": 2023},
        )

        self.order_active = Order.objects.create(
            inventory=self.inventory,
            start_date="2023-01-01",
            embargo_date="2024-01-01",
            is_active=True,
        )

        self.order_inactive = Order.objects.create(
            inventory=self.inventory,
            start_date="2023-02-01",
            embargo_date="2024-02-01",
            is_active=False,
        )

    def test_deactivate_active_order(self):
        """Test deactivating an active order"""
        response = self.client.patch(
            f"/orders/{self.order_active.id}/deactivate/",
            {"is_active": False},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data["is_active"])

        # Verify in database
        self.order_active.refresh_from_db()
        self.assertFalse(self.order_active.is_active)

    def test_activate_inactive_order(self):
        """Test activating an inactive order"""
        response = self.client.patch(
            f"/orders/{self.order_inactive.id}/deactivate/",
            {"is_active": True},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["is_active"])

        self.order_inactive.refresh_from_db()
        self.assertTrue(self.order_inactive.is_active)

    def test_deactivate_order_missing_is_active_field(self):
        """Test deactivate endpoint without is_active field"""
        response = self.client.patch(
            f"/orders/{self.order_active.id}/deactivate/",
            {},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.data)

    def test_deactivate_nonexistent_order(self):
        """Test deactivating a nonexistent order"""
        response = self.client.patch(
            "/orders/99999/deactivate/",
            {"is_active": False},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 404)
        self.assertIn("error", response.data)

    def test_deactivate_order_returns_full_data(self):
        """Test that deactivate returns full order data"""
        response = self.client.patch(
            f"/orders/{self.order_active.id}/deactivate/",
            {"is_active": False},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("id", response.data)
        self.assertIn("inventory", response.data)
        self.assertIn("start_date", response.data)
        self.assertIn("embargo_date", response.data)
        self.assertIn("tags", response.data)
        self.assertIn("is_active", response.data)

    def test_deactivate_order_multiple_times(self):
        """Test setting is_active multiple times"""
        # First deactivate
        response1 = self.client.patch(
            f"/orders/{self.order_active.id}/deactivate/",
            {"is_active": False},
            content_type="application/json",
        )
        self.assertEqual(response1.status_code, 200)
        self.assertFalse(response1.data["is_active"])

        response2 = self.client.patch(
            f"/orders/{self.order_active.id}/deactivate/",
            {"is_active": True},
            content_type="application/json",
        )
        self.assertEqual(response2.status_code, 200)
        self.assertTrue(response2.data["is_active"])

        response3 = self.client.patch(
            f"/orders/{self.order_active.id}/deactivate/",
            {"is_active": False},
            content_type="application/json",
        )
        self.assertEqual(response3.status_code, 200)
        self.assertFalse(response3.data["is_active"])

        self.order_active.refresh_from_db()
        self.assertFalse(self.order_active.is_active)


class OrderListBetweenDatesViewTest(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.inventory_type = InventoryType.objects.create(name="Movie")

        self.language = InventoryLanguage.objects.create(name="English")

        self.inventory = Inventory.objects.create(
            name="Test Movie",
            type=self.inventory_type,
            language=self.language,
            metadata={"year": 2023},
        )

       
        self.order_1 = Order.objects.create(
            inventory=self.inventory,
            start_date="2023-01-01",
            embargo_date="2023-03-01",
        )

        self.order_2 = Order.objects.create(
            inventory=self.inventory,
            start_date="2023-02-01",
            embargo_date="2023-04-01",
        )

        self.order_3 = Order.objects.create(
            inventory=self.inventory,
            start_date="2023-05-01",
            embargo_date="2023-07-01",
        )

        self.order_4 = Order.objects.create(
            inventory=self.inventory,
            start_date="2023-06-01",
            embargo_date="2023-08-01",
        )

    def test_list_orders_between_dates_inclusive(self):
        """Test listing orders between specific dates (inclusive)"""
        response = self.client.get(
            "/orders/between-dates/?start_date=2023-01-01&embargo_date=2023-04-01"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 2)
        ids = [item["id"] for item in response.data]
        self.assertIn(self.order_1.id, ids)
        self.assertIn(self.order_2.id, ids)

    def test_list_orders_between_dates_no_matches(self):
        """Test listing orders with date range that has no matches"""
        response = self.client.get(
            "/orders/between-dates/?start_date=2023-09-01&embargo_date=2023-11-01"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 0)

    def test_list_orders_between_dates_all_match(self):
        """Test listing orders with wide date range"""
        response = self.client.get(
            "/orders/between-dates/?start_date=2023-01-01&embargo_date=2023-08-01"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 4)

    def test_list_orders_between_dates_missing_start_date(self):
        """Test with missing start_date parameter"""
        response = self.client.get(
            "/orders/between-dates/?embargo_date=2023-04-01"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 4)

    def test_list_orders_between_dates_missing_embargo_date(self):
        """Test with missing embargo_date parameter"""
        response = self.client.get(
            "/orders/between-dates/?start_date=2023-01-01"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 4)
        
class OrderTagsOnOrderViewTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.inventory_type = InventoryType.objects.create(name="Movie")
        self.language = InventoryLanguage.objects.create(name="English")
        self.inventory = Inventory.objects.create(
            name="Test Movie",
            type=self.inventory_type,
            language=self.language,
            metadata={"year": 2023},
        )

        self.tag_1 = OrderTag.objects.create(name="Action")
        self.tag_2 = OrderTag.objects.create(name="Drama")

        self.order = Order.objects.create(
            inventory=self.inventory,
            start_date="2023-01-01",
            embargo_date="2023-03-01",
        )
        self.order.tags.add(self.tag_1, self.tag_2)

    def test_list_tags_for_order(self):
        response = self.client.get(f"/orders/{self.order.id}/tags/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 2)
        tag_names = [tag["name"] for tag in response.data]
        self.assertIn("Action", tag_names)
        self.assertIn("Drama", tag_names)

    def test_list_tags_for_nonexistent_order(self):
        response = self.client.get("/orders/99999/tags/")

        self.assertEqual(response.status_code, 404)
        self.assertIn("error", response.data)
        
    