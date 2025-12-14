"""
Django admin configuration for catalog app.
"""

from django.contrib import admin
from apps.catalog.models import Category, Product, ProductVariant, ProductImage


class ProductImageInline(admin.TabularInline):
    """
    Inline admin for product images.
    """

    model = ProductImage
    extra = 1
    fields = ["image", "alt_text", "is_primary", "order"]


class ProductVariantInline(admin.TabularInline):
    """
    Inline admin for product variants.
    """

    model = ProductVariant
    extra = 0
    fields = ["name", "sku", "price", "stock_quantity", "is_active", "order"]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """
    Admin interface for Category model.
    """

    list_display = ["name", "parent", "is_active", "order", "created_at"]
    list_filter = ["is_active", "parent"]
    search_fields = ["name", "description"]
    prepopulated_fields = {"slug": ("name",)}
    fieldsets = (
        ("Basic Information", {"fields": ("name", "slug", "description", "parent")}),
        ("Media", {"fields": ("image",)}),
        ("Display Settings", {"fields": ("is_active", "order")}),
        (
            "SEO",
            {"fields": ("meta_title", "meta_description"), "classes": ("collapse",)},
        ),
    )


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """
    Admin interface for Product model.
    """

    list_display = [
        "name",
        "sku",
        "category",
        "base_price",
        "stock_quantity",
        "is_active",
        "is_featured",
    ]
    list_filter = ["is_active", "is_featured", "category", "track_inventory"]
    search_fields = ["name", "sku", "description"]
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ProductVariantInline, ProductImageInline]

    fieldsets = (
        ("Basic Information", {"fields": ("name", "slug", "sku", "category")}),
        ("Descriptions", {"fields": ("short_description", "description")}),
        ("Pricing", {"fields": ("base_price", "compare_at_price", "cost_price")}),
        (
            "Inventory",
            {"fields": ("stock_quantity", "track_inventory", "allow_backorder")},
        ),
        (
            "Physical Properties",
            {"fields": ("weight", "dimensions"), "classes": ("collapse",)},
        ),
        ("Status", {"fields": ("is_active", "is_featured")}),
        (
            "SEO",
            {"fields": ("meta_title", "meta_description"), "classes": ("collapse",)},
        ),
        ("Extra Data", {"fields": ("extra_data",), "classes": ("collapse",)}),
    )


@admin.register(ProductVariant)
class ProductVariantAdmin(admin.ModelAdmin):
    """
    Admin interface for ProductVariant model.
    """

    list_display = ["product", "name", "sku", "price", "stock_quantity", "is_active"]
    list_filter = ["is_active", "product"]
    search_fields = ["name", "sku", "product__name"]

    fieldsets = (
        ("Basic Information", {"fields": ("product", "name", "sku")}),
        ("Pricing", {"fields": ("price", "compare_at_price")}),
        ("Inventory", {"fields": ("stock_quantity",)}),
        ("Attributes", {"fields": ("attributes",)}),
        ("Physical Properties", {"fields": ("weight",), "classes": ("collapse",)}),
        ("Display", {"fields": ("is_active", "order")}),
    )


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    """
    Admin interface for ProductImage model.
    """

    list_display = ["product", "variant", "alt_text", "is_primary", "order"]
    list_filter = ["is_primary", "product"]
    search_fields = ["product__name", "alt_text"]

    fieldsets = (
        ("Basic Information", {"fields": ("product", "variant", "image", "alt_text")}),
        ("Display Settings", {"fields": ("is_primary", "order")}),
    )
