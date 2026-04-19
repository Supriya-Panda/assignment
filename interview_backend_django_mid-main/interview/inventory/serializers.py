from rest_framework import serializers

from interview.inventory.models import (
    Inventory,
    InventoryLanguage,
    InventoryTag,
    InventoryType,
)


class InventoryTagSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryTag
        fields = ["id", "name", "is_active"]


class InventoryLanguageSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryLanguage
        fields = ["id", "name"]


class InventoryTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryType
        fields = ["id", "name"]


class InventorySerializer(serializers.ModelSerializer):
    type = InventoryTypeSerializer(read_only=True)
    language = InventoryLanguageSerializer(read_only=True)
    tags = InventoryTagSerializer(many=True, read_only=True)
    metadata = serializers.JSONField()

    class Meta:
        model = Inventory
        fields = ["id", "name", "type", "language", "tags", "metadata"]

    def create(self, validated_data):
        """Handle creation with nested object data"""
        type_data = self.initial_data.get("type")
        language_data = self.initial_data.get("language")
        tags_data = self.initial_data.get("tags", [])

        if type_data and isinstance(type_data, dict):
            type_obj, _ = InventoryType.objects.get_or_create(name=type_data.get("name"))
            validated_data["type"] = type_obj

        if language_data and isinstance(language_data, dict):
            language_obj, _ = InventoryLanguage.objects.get_or_create(name=language_data.get("name"))
            validated_data["language"] = language_obj

        inventory = Inventory.objects.create(**validated_data)

        for tag_data in tags_data:
            if isinstance(tag_data, dict):
                tag_obj, _ = InventoryTag.objects.get_or_create(name=tag_data.get("name"))
                inventory.tags.add(tag_obj)

        return inventory
