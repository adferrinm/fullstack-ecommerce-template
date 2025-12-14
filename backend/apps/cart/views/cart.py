"""
Cart API views.
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from apps.cart.models import Cart, CartItem
from apps.cart.serializers import (
    CartSerializer,
    AddToCartSerializer,
    UpdateCartItemSerializer,
)
from apps.cart.services.cart_service import CartService
from apps.core.exceptions import InsufficientStockException, InvalidCartException


class CartViewSet(viewsets.ViewSet):
    """
    ViewSet for shopping cart operations.

    retrieve: Get current cart
    add_item: Add item to cart
    update_item: Update item quantity
    remove_item: Remove item from cart
    clear: Clear all items from cart
    """

    permission_classes = [AllowAny]

    def get_cart(self, request):
        """
        Helper method to get or create cart for current session/user.
        """
        if request.user.is_authenticated:
            cart = CartService.get_or_create_cart(user=request.user)
        else:
            # Get or create session key
            if not request.session.session_key:
                request.session.create()
            session_key = request.session.session_key
            cart = CartService.get_or_create_cart(session_key=session_key)

        return cart

    def retrieve(self, request, pk=None):
        """
        Get current cart.

        GET /api/v1/cart/
        """
        cart = self.get_cart(request)
        serializer = CartSerializer(cart)
        return Response(serializer.data)

    @action(detail=False, methods=["post"])
    def add_item(self, request):
        """
        Add an item to the cart.

        POST /api/v1/cart/add_item/
        Body: {
            "product_id": "uuid",
            "variant_id": "uuid" (optional),
            "quantity": 1
        }
        """
        serializer = AddToCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        cart = self.get_cart(request)

        try:
            CartService.add_item(
                cart=cart,
                product_id=serializer.validated_data["product_id"],
                variant_id=serializer.validated_data.get("variant_id"),
                quantity=serializer.validated_data.get("quantity", 1),
            )

            # Return updated cart
            cart.refresh_from_db()
            cart_serializer = CartSerializer(cart)
            return Response(cart_serializer.data, status=status.HTTP_200_OK)

        except (InsufficientStockException, InvalidCartException) as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=["patch"], url_path="update_item/(?P<item_id>[^/.]+)")
    def update_item(self, request, item_id=None):
        """
        Update cart item quantity.

        PATCH /api/v1/cart/update_item/{item_id}/
        Body: {
            "quantity": 2
        }
        """
        serializer = UpdateCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            CartService.update_item_quantity(
                cart_item_id=item_id, quantity=serializer.validated_data["quantity"]
            )

            # Return updated cart
            cart = self.get_cart(request)
            cart_serializer = CartSerializer(cart)
            return Response(cart_serializer.data, status=status.HTTP_200_OK)

        except (InsufficientStockException, InvalidCartException) as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(
        detail=False, methods=["delete"], url_path="remove_item/(?P<item_id>[^/.]+)"
    )
    def remove_item(self, request, item_id=None):
        """
        Remove item from cart.

        DELETE /api/v1/cart/remove_item/{item_id}/
        """
        try:
            CartService.remove_item(cart_item_id=item_id)

            # Return updated cart
            cart = self.get_cart(request)
            cart_serializer = CartSerializer(cart)
            return Response(cart_serializer.data, status=status.HTTP_200_OK)

        except InvalidCartException as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=["delete"])
    def clear(self, request):
        """
        Clear all items from cart.

        DELETE /api/v1/cart/clear/
        """
        cart = self.get_cart(request)
        CartService.clear_cart(cart)

        # Return empty cart
        cart.refresh_from_db()
        serializer = CartSerializer(cart)
        return Response(serializer.data, status=status.HTTP_200_OK)
