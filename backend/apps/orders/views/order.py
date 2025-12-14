"""
Order API views.
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.orders.models import Order
from apps.orders.serializers import (
    OrderListSerializer,
    OrderDetailSerializer,
    CreateOrderSerializer,
    CancelOrderSerializer,
)
from apps.orders.services.order_service import OrderService
from apps.cart.services.cart_service import CartService
from apps.core.exceptions import InvalidCartException, InsufficientStockException


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for order operations.

    list: Get all orders for authenticated user
    retrieve: Get order detail by order_number
    create_order: Create order from cart
    cancel: Cancel an order
    """

    permission_classes = [IsAuthenticated]
    lookup_field = "order_number"

    def get_queryset(self):
        """
        Return orders for authenticated user only.
        """
        return Order.objects.filter(
            customer=self.request.user.customer_profile
        ).prefetch_related("items")

    def get_serializer_class(self):
        """
        Return appropriate serializer based on action.
        """
        if self.action == "list":
            return OrderListSerializer
        return OrderDetailSerializer

    @action(detail=False, methods=["post"])
    def create_order(self, request):
        """
        Create an order from the user's cart.

        POST /api/v1/orders/create_order/
        Body: {
            "shipping_address": {...},
            "billing_address": {...},
            "payment_method": "stripe",
            "notes": "Please deliver after 5pm"
        }
        """
        serializer = CreateOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Get user's cart
        cart = CartService.get_or_create_cart(user=request.user)

        try:
            # Create order
            order = OrderService.create_order_from_cart(
                cart=cart,
                customer=request.user.customer_profile,
                shipping_address=serializer.validated_data["shipping_address"],
                billing_address=serializer.validated_data["billing_address"],
                payment_method=serializer.validated_data.get(
                    "payment_method", "pending"
                ),
            )

            # Add notes if provided
            if serializer.validated_data.get("notes"):
                order.notes = serializer.validated_data["notes"]
                order.save(update_fields=["notes"])

            # Return created order
            order_serializer = OrderDetailSerializer(order)
            return Response(order_serializer.data, status=status.HTTP_201_CREATED)

        except (InvalidCartException, InsufficientStockException) as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["post"])
    def cancel(self, request, order_number=None):
        """
        Cancel an order.

        POST /api/v1/orders/{order_number}/cancel/
        Body: {
            "reason": "Changed my mind"
        }
        """
        order = self.get_object()

        serializer = CancelOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            order = OrderService.cancel_order(
                order=order, reason=serializer.validated_data.get("reason", "")
            )

            # Return updated order
            order_serializer = OrderDetailSerializer(order)
            return Response(order_serializer.data, status=status.HTTP_200_OK)

        except InvalidCartException as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
