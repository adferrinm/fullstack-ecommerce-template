"""
Custom exceptions for the ecommerce platform.
"""


class EcommerceException(Exception):
    """
    Base exception for all ecommerce-related errors.
    """

    default_message = "An error occurred in the ecommerce platform."

    def __init__(self, message=None):
        self.message = message or self.default_message
        super().__init__(self.message)


class InsufficientStockException(EcommerceException):
    """
    Raised when trying to add more items to cart than available in stock.
    """

    default_message = "Insufficient stock available."


class InvalidCartException(EcommerceException):
    """
    Raised when cart operation is invalid (e.g., empty cart checkout).
    """

    default_message = "Invalid cart operation."


class PaymentFailedException(EcommerceException):
    """
    Raised when payment processing fails.
    """

    default_message = "Payment processing failed."


class InvalidOrderStateException(EcommerceException):
    """
    Raised when trying to perform an invalid state transition on an order.
    """

    default_message = "Invalid order state transition."


class ProductNotFoundException(EcommerceException):
    """
    Raised when a product is not found.
    """

    default_message = "Product not found."
