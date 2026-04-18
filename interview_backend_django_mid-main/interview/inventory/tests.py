from datetime import datetime, timedelta

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from interview.inventory.models import Inventory, InventoryLanguage, InventoryType


class InventoryListAfterDateViewTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        
        # Create test inventory type
        self.inventory_type = InventoryType.objects.create(name="Movie")
        
        # Create test inventory language
        self.language = InventoryLanguage.objects.create(name="English")
        
        # Create test inventories with different creation dates
        self.today = timezone.now()
        self.yesterday = self.today - timedelta(days=1)
        self.two_days_ago = self.today - timedelta(days=2)
        self.three_days_ago = self.today - timedelta(days=3)
        
        # Create inventory from 3 days ago
        self.inventory_old = Inventory.objects.create(
            name="Old Movie",
            type=self.inventory_type,
            language=self.language,
            metadata={"year": 2020},
        )
        # Manually set created_at
        Inventory.objects.filter(id=self.inventory_old.id).update(
            created_at=self.three_days_ago
        )
        
        # Create inventory from 2 days ago
        self.inventory_2days = Inventory.objects.create(
            name="2 Days Ago Movie",
            type=self.inventory_type,
            language=self.language,
            metadata={"year": 2021},
        )
        Inventory.objects.filter(id=self.inventory_2days.id).update(
            created_at=self.two_days_ago
        )
        
        # Create inventory from yesterday
        self.inventory_yesterday = Inventory.objects.create(
            name="Yesterday Movie",
            type=self.inventory_type,
            language=self.language,
            metadata={"year": 2022},
        )
        Inventory.objects.filter(id=self.inventory_yesterday.id).update(
            created_at=self.yesterday
        )
        
        # Create inventory from today
        self.inventory_today = Inventory.objects.create(
            name="Today Movie",
            type=self.inventory_type,
            language=self.language,
            metadata={"year": 2023},
        )

    def test_inventory_after_date_with_valid_date(self):
        """Test listing inventory items created after a specific date"""
        date_str = self.two_days_ago.date().isoformat()
        response = self.client.get(f"/inventory/after-date/?date={date_str}")
        
        self.assertEqual(response.status_code, 200)
        # Should return items created after two days ago (yesterday and today)
        self.assertEqual(len(response.data), 2)
        names = [item["name"] for item in response.data]
        self.assertIn("Yesterday Movie", names)
        self.assertIn("Today Movie", names)

    def test_inventory_after_date_no_date_parameter(self):
        """Test listing all inventory items when no date is provided"""
        response = self.client.get("/inventory/after-date/")
        
        self.assertEqual(response.status_code, 200)
        # Should return all inventory items
        self.assertEqual(len(response.data), 4)

    def test_inventory_after_date_with_invalid_date_format(self):
        """Test with invalid date format"""
        response = self.client.get("/inventory/after-date/?date=invalid-date")
        
        self.assertEqual(response.status_code, 200)
        # Should return empty list for invalid date format
        self.assertEqual(len(response.data), 0)

    def test_inventory_after_date_with_future_date(self):
        """Test with a future date"""
        future_date = (self.today + timedelta(days=10)).date().isoformat()
        response = self.client.get(f"/inventory/after-date/?date={future_date}")
        
        self.assertEqual(response.status_code, 200)
        # Should return no items if date is in the future
        self.assertEqual(len(response.data), 0)

    def test_inventory_after_date_with_old_date(self):
        """Test with a very old date"""
        old_date = (self.three_days_ago - timedelta(days=10)).date().isoformat()
        response = self.client.get(f"/inventory/after-date/?date={old_date}")
        
        self.assertEqual(response.status_code, 200)
        # Should return all items
        self.assertEqual(len(response.data), 4)

    def test_inventory_after_date_serializer_structure(self):
        """Test that returned data has the correct structure"""
        date_str = self.two_days_ago.date().isoformat()
        response = self.client.get(f"/inventory/after-date/?date={date_str}")
        
        self.assertEqual(response.status_code, 200)
        self.assertGreater(len(response.data), 0)
        
        # Check structure of returned data
        item = response.data[0]
        self.assertIn("id", item)
        self.assertIn("name", item)
        self.assertIn("type", item)
        self.assertIn("language", item)
        self.assertIn("tags", item)
        self.assertIn("metadata", item)


class InventoryPaginationTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.inventory_type = InventoryType.objects.create(name="Movie")
        self.language = InventoryLanguage.objects.create(name="English")

        for index in range(6):
            Inventory.objects.create(
                name=f"Movie {index}",
                type=self.inventory_type,
                language=self.language,
                metadata={"year": 2020 + index},
            )

    def test_inventory_list_default_pagination(self):
        response = self.client.get("/inventory/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 3)
        self.assertEqual(response.data[0]["name"], "Movie 0")
        self.assertEqual(response.data[2]["name"], "Movie 2")

    def test_inventory_list_offset_pagination(self):
        response = self.client.get("/inventory/?offset=3&limit=3")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 3)
        self.assertEqual(response.data[0]["name"], "Movie 3")
        self.assertEqual(response.data[2]["name"], "Movie 5")

    def test_inventory_list_limit_caps_at_three(self):
        response = self.client.get("/inventory/?limit=10")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 3)
        self.assertEqual(response.data[0]["name"], "Movie 0")
