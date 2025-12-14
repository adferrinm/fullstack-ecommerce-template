"""
Category model for organizing products.
"""

from django.db import models
from apps.core.models import TimestampedModel
from apps.core.utils.slug import generate_unique_slug


class Category(TimestampedModel):
    """
    Product category model with hierarchical support (parent-child relationship).
    Categories can be nested to create a category tree.
    """

    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, db_index=True)
    description = models.TextField(blank=True)

    # Hierarchical structure
    parent = models.ForeignKey(
        "self", on_delete=models.CASCADE, null=True, blank=True, related_name="children"
    )

    # Media
    image = models.ImageField(
        upload_to="categories/",
        null=True,
        blank=True,
        help_text="Category thumbnail image",
    )

    # Display settings
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(
        default=0, help_text="Display order (lower numbers appear first)"
    )

    # SEO fields
    meta_title = models.CharField(max_length=255, blank=True)
    meta_description = models.TextField(blank=True)

    class Meta:
        db_table = "categories"
        ordering = ["order", "name"]
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        indexes = [
            models.Index(fields=["slug"]),
            models.Index(fields=["is_active", "order"]),
        ]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        """
        Auto-generate slug if not provided.
        """
        if not self.slug:
            self.slug = generate_unique_slug(Category, self.name)
        super().save(*args, **kwargs)

    def get_ancestors(self):
        """
        Get all ancestor categories (parent, grandparent, etc.).
        """
        ancestors = []
        current = self.parent
        while current:
            ancestors.append(current)
            current = current.parent
        return ancestors

    def get_descendants(self):
        """
        Get all descendant categories (children, grandchildren, etc.).
        """
        descendants = list(self.children.all())
        for child in self.children.all():
            descendants.extend(child.get_descendants())
        return descendants

    @property
    def full_path(self):
        """
        Get the full category path (e.g., "Electronics > Computers > Laptops").
        """
        ancestors = self.get_ancestors()
        ancestors.reverse()
        path = [cat.name for cat in ancestors] + [self.name]
        return " > ".join(path)
