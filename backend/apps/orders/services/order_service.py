"""
Order service - Business logic for order operations.
"""

from django.db import transaction
from django.utils import timezone
from decimal import Decimal
from apps.orders.models import Order, OrderItem
from apps.cart.models import Cart
from apps.core.exceptions import InvalidCartException, InsufficientStockException
from apps.core.models import SiteConfiguration


class OrderService:
    """
    Service class for managing order operations.
    Handles order creation, status updates, and order management.
    """

    @staticmethod
    @transaction.atomic
    def create_order_from_cart(
        cart, customer, shipping_address, billing_address, payment_method="pending"
    ):
        """
        Create an order from a shopping cart.

        Args:
            cart: Cart instance
            customer: User instance
            shipping_address: dict with shipping address
            billing_address: dict with billing address
            payment_method: str payment method identifier

        Returns:
            Order instance

        Raises:
            InvalidCartException: If cart is empty or invalid
            InsufficientStockException: If stock is not available
        """
        # Validate cart
        if not cart.items.exists():
            raise InvalidCartException("Cannot create order from empty cart")

        # Validate stock for all items
        for cart_item in cart.items.all():
            cart_item.validate_stock()

        # Calculate totals
        from apps.cart.services.cart_service import CartService

        totals = CartService.calculate_totals(cart)

        # Create order
        order = Order.objects.create(
            customer=customer,
            status=Order.OrderStatus.PENDING,
            payment_status=Order.PaymentStatus.PENDING,
            subtotal=totals["subtotal"],
            tax=totals["tax"],
            shipping_cost=totals["shipping"],
            discount=Decimal("0.00"),
            total=totals["total"],
            shipping_address=shipping_address,
            billing_address=billing_address,
            payment_method=payment_method,
        )

        # Create order items from cart items
        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                variant=cart_item.variant,
                quantity=cart_item.quantity,
                unit_price=cart_item.price_at_addition,
            )

        # Reduce stock
        OrderService._reduce_stock(order)

        # Clear cart
        cart.clear()

        return order

    @staticmethod
    @transaction.atomic
    def _reduce_stock(order):
        """
        Reduce stock for all items in an order.

        Args:
            order: Order instance
        """
        for item in order.items.all():
            if item.variant:
                # Reduce variant stock
                item.variant.stock_quantity -= item.quantity
                item.variant.save(update_fields=["stock_quantity"])
            else:
                # Reduce product stock
                if item.product.track_inventory:
                    item.product.stock_quantity -= item.quantity
                    item.product.save(update_fields=["stock_quantity"])

    @staticmethod
    @transaction.atomic
    def _restore_stock(order):
        """
        Restore stock for all items in an order (used for cancellations).

        Args:
            order: Order instance
        """
        for item in order.items.all():
            if item.variant:
                # Restore variant stock
                item.variant.stock_quantity += item.quantity
                item.variant.save(update_fields=["stock_quantity"])
            else:
                # Restore product stock
                if item.product.track_inventory:
                    item.product.stock_quantity += item.quantity
                    item.product.save(update_fields=["stock_quantity"])

    @staticmethod
    @transaction.atomic
    def update_order_status(order, new_status):
        """
        Update order status and set appropriate timestamps.

        Args:
            order: Order instance
            new_status: New status from Order.OrderStatus

        Returns:
            Updated Order instance
        """
        old_status = order.status
        order.status = new_status

        # Update timestamps based on status
        now = timezone.now()

        if new_status == Order.OrderStatus.PAID and not order.paid_at:
            order.paid_at = now
            order.payment_status = Order.PaymentStatus.PAID

        elif new_status == Order.OrderStatus.SHIPPED and not order.shipped_at:
            order.shipped_at = now

        elif new_status == Order.OrderStatus.DELIVERED and not order.delivered_at:
            order.delivered_at = now

        elif new_status == Order.OrderStatus.CANCELLED:
            # Restore stock when order is cancelled
            OrderService._restore_stock(order)

        order.save()

        return order

    @staticmethod
    @transaction.atomic
    def cancel_order(order, reason=""):
        """
        Cancel an order.

        Args:
            order: Order instance
            reason: Cancellation reason

        Returns:
            Updated Order instance

        Raises:
            InvalidCartException: If order cannot be cancelled
        """
        if not order.can_cancel:
            raise InvalidCartException(
                f"Order {order.order_number} cannot be cancelled (current status: {order.status})"
            )

        # Add cancellation reason to admin notes
        if reason:
            order.admin_notes = (
                f"{order.admin_notes}\n\nCancellation reason: {reason}".strip()
            )

        # Update status (this will also restore stock)
        return OrderService.update_order_status(order, Order.OrderStatus.CANCELLED)

    @staticmethod
    def get_customer_orders(customer, status=None):
        """
        Get all orders for a customer, optionally filtered by status.

        Args:
            customer: Customer instance
            status: Optional status filter

        Returns:
            QuerySet of Order instances
        """
        queryset = Order.objects.filter(customer=customer)

        if status:
            queryset = queryset.filter(status=status)

        return queryset.order_by("-placed_at")

    @staticmethod
    def calculate_order_totals(order):
        """
        Recalculate order totals (useful if items are modified).

        Args:
            order: Order instance

        Returns:
            dict with updated totals
        """
        config = SiteConfiguration.get_config()

        # Calculate subtotal from items
        subtotal = sum(item.subtotal for item in order.items.all())

        # Calculate tax
        tax_rate = config.default_tax_rate / 100
        tax = subtotal * tax_rate

        # TODO: Recalculate shipping if needed
        shipping = order.shipping_cost

        # Calculate total
        total = subtotal + tax + shipping - order.discount

        return {
            "subtotal": subtotal,
            "tax": tax,
            "shipping": shipping,
            "discount": order.discount,
            "total": total,
        }
