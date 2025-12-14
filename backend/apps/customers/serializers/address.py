"""
Address serializers.
"""

from rest_framework import serializers
from apps.customers.models import Address


class AddressSerializer(serializers.ModelSerializer):
    """
    Serializer for customer addresses.
    """

    full_name = serializers.ReadOnlyField()

    class Meta:
        model = Address
        fields = [
            "id",
            "label",
            "first_name",
            "last_name",
            "full_name",
            "company",
            "phone",
            "address_line_1",
            "address_line_2",
            "city",
            "state",
            "postal_code",
            "country",
            "is_default_shipping",
            "is_default_billing",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def create(self, validated_data):
        """
        Create address for current customer.
        """
        customer = self.context["request"].user.customer_profile
        validated_data["customer"] = customer
        return super().create(validated_data)


class AddressCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating addresses.
    """

    class Meta:
        model = Address
        fields = [
            "label",
            "first_name",
            "last_name",
            "company",
            "phone",
            "address_line_1",
            "address_line_2",
            "city",
            "state",
            "postal_code",
            "country",
            "is_default_shipping",
            "is_default_billing",
        ]
