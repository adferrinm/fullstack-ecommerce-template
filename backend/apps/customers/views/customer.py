"""
Customer profile API views.
"""

from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.customers.models import Customer
from apps.customers.serializers import CustomerSerializer


class CustomerViewSet(viewsets.ViewSet):
    """
    ViewSet for customer profile management.

    retrieve: Get customer profile
    update: Update customer profile
    partial_update: Partially update customer profile
    """

    permission_classes = [IsAuthenticated]

    def retrieve(self, request, pk=None):
        """
        Get customer profile.

        GET /api/v1/customers/profile/
        """
        customer = request.user.customer_profile
        serializer = CustomerSerializer(customer)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def update(self, request, pk=None):
        """
        Update customer profile.

        PUT /api/v1/customers/profile/
        """
        customer = request.user.customer_profile
        serializer = CustomerSerializer(customer, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data, status=status.HTTP_200_OK)

    def partial_update(self, request, pk=None):
        """
        Partially update customer profile.

        PATCH /api/v1/customers/profile/
        """
        customer = request.user.customer_profile
        serializer = CustomerSerializer(customer, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data, status=status.HTTP_200_OK)
