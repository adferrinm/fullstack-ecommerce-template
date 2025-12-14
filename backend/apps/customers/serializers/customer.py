"""
Customer serializers.
"""

from rest_framework import serializers
from django.contrib.auth.models import User
from apps.customers.models import Customer


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for User model (read-only fields).
    """

    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "email", "first_name", "last_name", "full_name"]
        read_only_fields = ["id", "email"]

    def get_full_name(self, obj):
        """
        Get user's full name.
        """
        return obj.get_full_name() or obj.email


class CustomerSerializer(serializers.ModelSerializer):
    """
    Serializer for Customer profile.
    """

    user = UserSerializer(read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    first_name = serializers.CharField(source="user.first_name")
    last_name = serializers.CharField(source="user.last_name")
    full_name = serializers.ReadOnlyField()

    class Meta:
        model = Customer
        fields = [
            "user",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "phone",
            "date_of_birth",
            "accepts_marketing",
            "created_at",
        ]

    def update(self, instance, validated_data):
        """
        Update customer and user data.
        """
        # Update user fields
        user_data = validated_data.pop("user", {})
        if user_data:
            user = instance.user
            user.first_name = user_data.get("first_name", user.first_name)
            user.last_name = user_data.get("last_name", user.last_name)
            user.save()

        # Update customer fields
        instance.phone = validated_data.get("phone", instance.phone)
        instance.date_of_birth = validated_data.get(
            "date_of_birth", instance.date_of_birth
        )
        instance.accepts_marketing = validated_data.get(
            "accepts_marketing", instance.accepts_marketing
        )
        instance.save()

        return instance
