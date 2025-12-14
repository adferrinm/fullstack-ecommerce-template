"""
Cart service - Business logic for cart operations.
"""

from django.db import transaction
from django.contrib.auth.models import User
from apps.cart.models import Cart, CartItem
from apps.catalog.models import Product, ProductVariant
from apps.core.exceptions import InsufficientStockException, InvalidCartException


class CartService:
    """
    Service class for managing shopping cart operations.
    Handles cart creation, item management, and cart merging.
    """

    @staticmethod
    def get_or_create_cart(session_key=None, user=None):
        """
        Get or create a cart for a session or user.

        Args:
            session_key: Session key for anonymous users
            user: Authenticated user

        Returns:
            Cart instance
        """
        if user and user.is_authenticated:
            # Get or create cart for authenticated user
            customer = user.customer_profile
            cart, created = Cart.objects.get_or_create(
                customer=customer, defaults={"session_key": None}
            )
        elif session_key:
            # Get or create cart for anonymous user
            cart, created = Cart.objects.get_or_create(
                session_key=session_key, customer__isnull=True
            )
        else:
            raise InvalidCartException("Either session_key or user must be provided")

        # Refresh expiration
        if not created:
            cart.refresh_expiration()

        return cart

    @staticmethod
    @transaction.atomic
    def add_item(cart, product_id, variant_id=None, quantity=1):
        """
        Add an item to the cart or update quantity if it already exists.

        Args:
            cart: Cart instance
            product_id: Product UUID
            variant_id: ProductVariant UUID (optional)
            quantity: Quantity to add

        Returns:
            CartItem instance

        Raises:
            InsufficientStockException: If not enough stock available
        """
        # Get product
        try:
            product = Product.objects.get(id=product_id, is_active=True)
        except Product.DoesNotExist:
            raise InvalidCartException(f"Product {product_id} not found or inactive")

        # Get variant if provided
        variant = None
        if variant_id:
            try:
                variant = ProductVariant.objects.get(
                    id=variant_id, product=product, is_active=True
                )
            except ProductVariant.DoesNotExist:
                raise InvalidCartException(
                    f"Variant {variant_id} not found or inactive"
                )

        # Check if item already exists in cart
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart, product=product, variant=variant, defaults={"quantity": quantity}
        )

        if not created:
            # Update quantity if item already exists
            cart_item.quantity += quantity
            cart_item.save()

        return cart_item

    @staticmethod
    @transaction.atomic
    def update_item_quantity(cart_item_id, quantity):
        """
        Update the quantity of a cart item.

        Args:
            cart_item_id: CartItem UUID
            quantity: New quantity

        Returns:
            CartItem instance

        Raises:
            InsufficientStockException: If not enough stock available
        """
        try:
            cart_item = CartItem.objects.get(id=cart_item_id)
        except CartItem.DoesNotExist:
            raise InvalidCartException(f"Cart item {cart_item_id} not found")

        if quantity <= 0:
            cart_item.delete()
            return None

        cart_item.quantity = quantity
        cart_item.save()  # This will trigger stock validation

        return cart_item

    @staticmethod
    @transaction.atomic
    def remove_item(cart_item_id):
        """
        Remove an item from the cart.

        Args:
            cart_item_id: CartItem UUID
        """
        try:
            cart_item = CartItem.objects.get(id=cart_item_id)
            cart_item.delete()
        except CartItem.DoesNotExist:
            raise InvalidCartException(f"Cart item {cart_item_id} not found")

    @staticmethod
    @transaction.atomic
    def clear_cart(cart):
        """
        Remove all items from a cart.

        Args:
            cart: Cart instance
        """
        cart.clear()

    @staticmethod
    @transaction.atomic
    def merge_carts(anonymous_cart, user_cart):
        """
        Merge an anonymous cart into a user cart.
        Called when a user logs in with items in their anonymous cart.

        Args:
            anonymous_cart: Cart instance (anonymous)
            user_cart: Cart instance (authenticated user)

        Returns:
            Merged cart instance (user_cart)
        """
        # Move all items from anonymous cart to user cart
        for item in anonymous_cart.items.all():
            # Check if item already exists in user cart
            existing_item = user_cart.items.filter(
                product=item.product, variant=item.variant
            ).first()

            if existing_item:
                # Merge quantities
                existing_item.quantity += item.quantity
                existing_item.save()
            else:
                # Move item to user cart
                item.cart = user_cart
                item.save()

        # Delete anonymous cart
        anonymous_cart.delete()

        return user_cart

    @staticmethod
    def calculate_totals(cart):
        """
        Calculate cart totals (subtotal, tax, shipping, total).

        Args:
            cart: Cart instance

        Returns:
            dict with totals
        """
        from apps.core.models import SiteConfiguration

        config = SiteConfiguration.get_config()

        subtotal = cart.subtotal
        tax_rate = config.default_tax_rate / 100  # Convert percentage to decimal
        tax = subtotal * tax_rate

        # TODO: Calculate shipping based on weight, destination, etc.
        shipping = 0

        total = subtotal + tax + shipping

        return {
            "subtotal": subtotal,
            "tax": tax,
            "tax_rate": config.default_tax_rate,
            "shipping": shipping,
            "total": total,
            "currency": config.currency,
            "item_count": cart.item_count,
        }
