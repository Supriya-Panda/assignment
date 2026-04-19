from rest_framework import serializers
from interview.inventory.serializers import InventorySerializer
from interview.inventory.models import Inventory, InventoryType, InventoryLanguage, InventoryTag as InvTag

from interview.order.models import Order, OrderTag


class OrderTagSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderTag
        fields = ["id", "name", "is_active"]


class OrderSerializer(serializers.ModelSerializer):
    inventory = InventorySerializer()
    tags = OrderTagSerializer(many=True)

    class Meta:
        model = Order
        fields = ["id", "inventory", "start_date", "embargo_date", "tags", "is_active"]

    def create(self, validated_data):
        inventory_data = self.initial_data.get("inventory")
        tags_data = self.initial_data.get("tags", [])

        validated_data.pop("tags", None)

        if inventory_data and isinstance(inventory_data, dict):
            type_data = inventory_data.get("type")
            language_data = inventory_data.get("language")
            inv_tags_data = inventory_data.get("tags", [])

            inv_validated_data = {
                "name": inventory_data["name"],
                "metadata": inventory_data.get("metadata", {})
            }

            if type_data and isinstance(type_data, dict):
                type_obj, _ = InventoryType.objects.get_or_create(name=type_data.get("name"))
                inv_validated_data["type"] = type_obj

            if language_data and isinstance(language_data, dict):
                language_obj, _ = InventoryLanguage.objects.get_or_create(name=language_data.get("name"))
                inv_validated_data["language"] = language_obj

            inventory = Inventory.objects.create(**inv_validated_data)

            for tag_data in inv_tags_data:
                if isinstance(tag_data, dict):
                    tag_obj, _ = InvTag.objects.get_or_create(name=tag_data.get("name"))
                    inventory.tags.add(tag_obj)

            validated_data["inventory"] = inventory

        order = Order.objects.create(**validated_data)

        for tag_data in tags_data:
            if isinstance(tag_data, dict):
                tag_obj, _ = OrderTag.objects.get_or_create(name=tag_data.get("name"))
                order.tags.add(tag_obj)

        return order
