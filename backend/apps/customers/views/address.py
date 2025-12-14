"""
Address API views.
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.customers.models import Address
from apps.customers.serializers import AddressSerializer, AddressCreateSerializer


class AddressViewSet(viewsets.ModelViewSet):
    """
    ViewSet for customer address management.

    list: Get all addresses for authenticated customer
    retrieve: Get a specific address
    create: Create a new address
    update: Update an address
    partial_update: Partially update an address
    destroy: Delete an address
    set_default_shipping: Set address as default shipping
    set_default_billing: Set address as default billing
    """

    permission_classes = [IsAuthenticated]
    serializer_class = AddressSerializer

    def get_queryset(self):
        """
        Return addresses for authenticated customer only.
        """
        return Address.objects.filter(customer=self.request.user.customer_profile)

    def get_serializer_class(self):
        """
        Return appropriate serializer based on action.
        """
        if self.action == "create":
            return AddressCreateSerializer
        return AddressSerializer

    def create(self, request):
        """
        Create a new address.

        POST /api/v1/customers/addresses/
        """
        serializer = self.get_serializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        address = serializer.save()

        # Return full address serializer
        response_serializer = AddressSerializer(address)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def set_default_shipping(self, request, pk=None):
        """
        Set address as default shipping address.

        POST /api/v1/customers/addresses/{id}/set_default_shipping/
        """
        address = self.get_object()
        address.is_default_shipping = True
        address.save()

        serializer = AddressSerializer(address)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"])
    def set_default_billing(self, request, pk=None):
        """
        Set address as default billing address.

        POST /api/v1/customers/addresses/{id}/set_default_billing/
        """
        address = self.get_object()
        address.is_default_billing = True
        address.save()

        serializer = AddressSerializer(address)
        return Response(serializer.data, status=status.HTTP_200_OK)
