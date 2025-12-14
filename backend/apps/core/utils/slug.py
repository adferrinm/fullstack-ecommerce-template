"""
Slug generation utilities.
"""

from django.utils.text import slugify
import random
import string


def generate_unique_slug(model_class, text, slug_field="slug"):
    """
    Generate a unique slug for a model instance.

    Args:
        model_class: The Django model class
        text: The text to slugify
        slug_field: The name of the slug field (default: 'slug')

    Returns:
        A unique slug string
    """
    base_slug = slugify(text)
    unique_slug = base_slug
    counter = 1

    # Keep trying until we find a unique slug
    while model_class.objects.filter(**{slug_field: unique_slug}).exists():
        unique_slug = f"{base_slug}-{counter}"
        counter += 1

    return unique_slug


def generate_random_string(length=8):
    """
    Generate a random string of specified length.
    Useful for generating SKUs, order numbers, etc.

    Args:
        length: Length of the string (default: 8)

    Returns:
        Random alphanumeric string
    """
    characters = string.ascii_uppercase + string.digits
    return "".join(random.choice(characters) for _ in range(length))


def generate_order_number(prefix="ORD"):
    """
    Generate a unique order number.
    Format: PREFIX-TIMESTAMP-RANDOM

    Args:
        prefix: Prefix for the order number (default: 'ORD')

    Returns:
        Order number string
    """
    from datetime import datetime

    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_part = generate_random_string(4)
    return f"{prefix}-{timestamp}-{random_part}"
