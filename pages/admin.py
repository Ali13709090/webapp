# pages/admin.py

from django.contrib import admin
from .models import (
    Product, Order, OrderItem, ProductImage, Review, Brand,
    BlogCategory, Tag, Post, WishlistItem, PostComment, Address,
    ProductCategory, ProductTag, Banner, Coupon, ShippingMethod,
    Ticket, TicketMessage,
    NewsletterSubscriber, ContactMessage  # مدل‌های جدید اضافه شدند
)


# ... (تمام ادمین‌های دیگر از Product تا ShippingMethod بدون تغییر باقی می‌مانند) ...

# ----- گالری تصاویر (بدون تغییر) -----
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    classes = ['collapse']


# ----- ثبت مدل محصول (بدون تغییر) -----
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'old_price', 'brand', 'category', 'stock', 'is_featured')
    list_filter = ('brand', 'category', 'is_featured')
    search_fields = ('name', 'description')
    inlines = [ProductImageInline]
    filter_horizontal = ('tags',)
    list_editable = ('price', 'old_price', 'stock', 'is_featured')


# ----- آیتم‌های سفارش (بدون تغییر) -----
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    raw_id_fields = ['product']
    extra = 0


# ----- ثبت مدل سفارش (بدون تغییر) -----
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'first_name', 'paid', 'total_price', 'shipping_method', 'shipping_cost', 'coupon',
                    'discount', 'created_at']
    list_filter = ['paid', 'created_at', 'shipping_method']
    search_fields = ['user__username', 'first_name', 'last_name', 'phone']
    inlines = [OrderItemInline]
    readonly_fields = ('coupon', 'discount', 'total_price', 'shipping_method', 'shipping_cost')


# ----- ثبت مدل نظرات (بدون تغییر) -----
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'rating', 'is_buyer', 'created_at')
    list_filter = ('rating', 'is_buyer', 'created_at')
    search_fields = ('user__username', 'product__name')
    readonly_fields = ('is_buyer',)


# ----- ثبت مدل برند (بدون تغییر) -----
@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


# ----- ثبت مدل‌های بلاگ (بدون تغییر) -----
@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'status', 'created_at')
    list_filter = ('status', 'category', 'created_at')
    search_fields = ('title', 'content')
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ('tags',)


@admin.register(PostComment)
class PostCommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'post', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'post__title', 'content')


# ----- مدل Wishlist (بدون تغییر) -----
@admin.register(WishlistItem)
class WishlistItemAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'added_at')
    search_fields = ('user__username', 'product__name')


# ----- ثبت مدل Address (بدون تغییر) -----
@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ('user', 'first_name', 'last_name', 'phone', 'is_default')
    list_filter = ('is_default',)
    search_fields = ('user__username', 'phone', 'address', 'postal_code')


# ----- ثبت مدل ProductCategory (بدون تغییر) -----
@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'parent')
    list_filter = ('parent',)
    prepopulated_fields = {'slug': ('name',)}


# ----- ثبت مدل ProductTag (بدون تغییر) -----
@admin.register(ProductTag)
class ProductTagAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


# ----- ثبت مدل Banner (بدون تغییر) -----
@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = ('title', 'link', 'position', 'is_active')
    list_filter = ('is_active', 'position')


# ----- ثبت مدل Coupon (بدون تغییر) -----
@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ('code', 'discount', 'valid_from', 'valid_to', 'active')
    list_filter = ('active', 'valid_from', 'valid_to')
    search_fields = ('code',)


# ----- ثبت مدل ShippingMethod (بدون تغییر) -----
@admin.register(ShippingMethod)
class ShippingMethodAdmin(admin.ModelAdmin):
    list_display = ('name', 'cost', 'is_active')
    list_filter = ('is_active',)
    list_editable = ('cost', 'is_active')


# ----- ثبت مدل‌های تیکت (بدون تغییر) -----
class TicketMessageReadOnlyInline(admin.TabularInline):
    model = TicketMessage
    fields = ('user', 'message', 'created_at')
    readonly_fields = ('user', 'message', 'created_at')
    can_delete = False
    extra = 0

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False


class TicketMessageWriteInline(admin.TabularInline):
    model = TicketMessage
    fields = ('message',)
    extra = 1
    can_delete = False
    verbose_name = "پاسخ جدید"
    verbose_name_plural = "ارسال پاسخ جدید"

    def has_view_permission(self, request, obj=None):
        return True

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'user', 'status', 'created_at', 'updated_at')
    list_filter = ('status', 'created_at')
    search_fields = ('title', 'user__username')
    readonly_fields = ('user', 'created_at', 'updated_at')
    inlines = [TicketMessageReadOnlyInline, TicketMessageWriteInline]
    actions = ['close_ticket', 'mark_as_pending']

    def save_formset(self, request, form, formset, change):
        if formset.model == TicketMessage:
            instances = formset.save(commit=False)
            for instance in instances:
                if not instance.pk:
                    instance.user = request.user
                    instance.save()

                    ticket = instance.ticket
                    if ticket.status != 'pending':
                        ticket.status = 'pending'
                        ticket.save()
            formset.save_m2m()
        else:
            super().save_formset(request, form, formset, change)

    def close_ticket(self, request, queryset):
        queryset.update(status='closed')

    close_ticket.short_description = "بستن تیکت‌های انتخاب شده"

    def mark_as_pending(self, request, queryset):
        queryset.update(status='pending')

    mark_as_pending.short_description = "تغییر وضعیت به (در حال بررسی)"


# ----- ثبت مدل‌های جدید خبرنامه و تماس با ما -----

@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'subscribed_at')
    list_filter = ('subscribed_at',)
    search_fields = ('email',)


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')
    list_editable = ('is_read',)
    readonly_fields = ('name', 'email', 'subject', 'message', 'created_at')