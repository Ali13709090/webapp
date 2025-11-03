# pages/models.py

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from decimal import Decimal


# ----- مدل ۱: برچسب محصول (ProductTag) -----
class ProductTag(models.Model):
    name = models.CharField(max_length=100, verbose_name="نام برچسب")
    slug = models.SlugField(max_length=100, unique=True, verbose_name="اسلاگ")

    class Meta:
        verbose_name = 'برچسب محصول'
        verbose_name_plural = 'برچسب‌های محصولات'

    def __str__(self):
        return self.name


# ----- مدل ۲: بنر اسلایدر (Banner) -----
class Banner(models.Model):
    BANNER_POSITIONS = (('hero', 'اسلایدر اصلی (بالای صفحه)'), ('mid', 'بنر میانی (کوچک)'),)
    title = models.CharField(max_length=200, verbose_name="عنوان")
    subtitle = models.CharField(max_length=300, blank=True, verbose_name="زیرنویس")
    image = models.ImageField(upload_to='banners/', verbose_name="تصویر بنر")
    link = models.URLField(verbose_name="لینک (URL)", blank=True)
    is_active = models.BooleanField(default=True, verbose_name="فعال باشد؟")
    position = models.CharField(max_length=10, choices=BANNER_POSITIONS, default='hero', verbose_name="موقعیت نمایش")

    class Meta:
        verbose_name = 'بنر'
        verbose_name_plural = 'بنرها'
        ordering = ('id',)

    def __str__(self):
        return self.title


# ----- مدل ۳: دسته‌بندی محصول (ProductCategory) -----
class ProductCategory(models.Model):
    name = models.CharField(max_length=100, verbose_name="نام دسته‌بندی")
    slug = models.SlugField(max_length=100, unique=True, verbose_name="اسلاگ (نامک)")
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='children',
                               verbose_name="دسته‌بندی والد")

    class Meta:
        verbose_name = 'دسته‌بندی محصول'
        verbose_name_plural = 'دسته‌بندی‌های محصولات'
        unique_together = ('slug', 'parent',)

    def __str__(self):
        full_path = [self.name]
        k = self.parent
        while k is not None:
            full_path.append(k.name)
            k = k.parent
        return ' > '.join(full_path[::-1])


# ----- مدل ۴: برند (Brand) -----
class Brand(models.Model):
    name = models.CharField(max_length=100, verbose_name="نام برند")
    slug = models.SlugField(max_length=100, unique=True, verbose_name="اسلاگ (نامک)")

    class Meta:
        verbose_name = 'برند'
        verbose_name_plural = 'برندها'

    def __str__(self):
        return self.name


# ----- مدل ۵: محصولات (Product) -----
class Product(models.Model):
    name = models.CharField(max_length=200, verbose_name="نام محصول")
    description = models.TextField(verbose_name="توضیحات")
    old_price = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True,
                                    verbose_name="قیمت قبلی (برای تخفیف)")
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name="قیمت (تومان)")
    main_image = models.ImageField(upload_to='products/', verbose_name="تصویر اصلی (کاور)", null=True, blank=True)
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, blank=True, related_name='products',
                              verbose_name="برند")
    stock = models.PositiveIntegerField(default=0, verbose_name="موجودی انبار")
    category = models.ForeignKey(ProductCategory, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name='products', verbose_name="دسته‌بندی")
    tags = models.ManyToManyField(ProductTag, blank=True, verbose_name="برچسب‌ها")
    is_featured = models.BooleanField(default=False, verbose_name="محصول شگفت‌انگیز (ویژه)؟")

    def __str__(self):
        return self.name

    def get_discount_percent(self):
        if self.old_price and self.old_price > self.price:
            discount = ((self.old_price - self.price) / self.old_price) * 100
            return int(discount)
        return None


# ----- مدل ۶: روش ارسال (ShippingMethod) -----
class ShippingMethod(models.Model):
    name = models.CharField(max_length=100, verbose_name="نام روش ارسال")
    description = models.CharField(max_length=255, verbose_name="توضیحات", blank=True)
    cost = models.DecimalField(max_digits=10, decimal_places=0, verbose_name="هزینه (تومان)")
    is_active = models.BooleanField(default=True, verbose_name="فعال")

    class Meta:
        verbose_name = 'روش ارسال'
        verbose_name_plural = 'روش‌های ارسال'

    def __str__(self):
        return f"{self.name} ({self.cost:,.0f} تومان)"


# ----- مدل ۷: کوپن تخفیف (Coupon) -----
class Coupon(models.Model):
    code = models.CharField(max_length=50, unique=True, verbose_name="کد تخفیف")
    valid_from = models.DateTimeField(verbose_name="معتبر از تاریخ")
    valid_to = models.DateTimeField(verbose_name="معتبر تا تاریخ")
    discount = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(100)], verbose_name="درصد تخفیف")
    active = models.BooleanField(default=True, verbose_name="فعال")

    class Meta:
        verbose_name = 'کد تخفیف'
        verbose_name_plural = 'کدهای تخفیف'

    def __str__(self):
        return self.code


# ----- مدل ۸: گالری تصاویر محصول (ProductImage) -----
class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images', verbose_name="محصول")
    image = models.ImageField(upload_to='product_gallery/', verbose_name="تصویر گالری")

    class Meta:
        verbose_name = 'تصویر گالری'
        verbose_name_plural = 'گالری تصاویر'

    def __str__(self):
        return f"تصویر برای {self.product.name}"


# ----- مدل ۹: نظرات (Review) -----
class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews', verbose_name="محصول")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews', verbose_name="کاربر")
    rating = models.PositiveIntegerField(verbose_name="امتیاز (از ۱ تا ۵)")
    comment = models.TextField(verbose_name="متن نظر")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    is_buyer = models.BooleanField(default=False, verbose_name="خریدار تایید شده")

    class Meta:
        ordering = ('-created_at',)
        verbose_name = 'نظر'
        verbose_name_plural = 'نظرات'

    def __str__(self):
        return f"نظر توسط {self.user.username} برای {self.product.name}"


# ----- مدل ۱۰: سفارش (Order) -----
class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="کاربر")
    first_name = models.CharField(max_length=100, verbose_name="نام")
    last_name = models.CharField(max_length=100, verbose_name="نام خانوادگی")
    phone = models.CharField(max_length=20, verbose_name="تلفن")
    address = models.TextField(verbose_name="آدرس کامل")
    postal_code = models.CharField(max_length=20, verbose_name="کد پستی")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")

    shipping_method = models.CharField(max_length=100, verbose_name="روش ارسال", blank=True)
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name="هزینه ارسال")

    total_price = models.DecimalField(max_digits=12, decimal_places=0, verbose_name="مبلغ کل (نهایی)")
    paid = models.BooleanField(default=False, verbose_name="پرداخت شده؟")
    coupon = models.ForeignKey(Coupon, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders',
                               verbose_name="کوپن")
    discount = models.IntegerField(default=0, validators=[MinValueValidator(0)], verbose_name="درصد تخفیف")

    class Meta:
        ordering = ('-created_at',)
        verbose_name = 'سفارش'
        verbose_name_plural = 'سفارش‌ها'

    def __str__(self):
        return f"سفارش {self.id} توسط {self.user.username}"

    def get_subtotal(self):
        return sum(item.get_cost() for item in self.items.all())

    def get_discount_amount(self):
        if self.discount > 0:
            subtotal = self.get_subtotal()
            return (subtotal * self.discount) / Decimal(100)
        return Decimal(0)


# ----- مدل ۱۱: آیتم‌های سفارش (OrderItem) -----
class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE, verbose_name="سفارش")
    product = models.ForeignKey(Product, related_name='order_items', on_delete=models.CASCADE, verbose_name="محصول")
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name="قیمت")
    quantity = models.PositiveIntegerField(default=1, verbose_name="تعداد")

    class Meta:
        verbose_name = 'آیتم سفارش'
        verbose_name_plural = 'آیتم‌های سفارش'

    def __str__(self):
        return f"{self.quantity} عدد از {self.product.name} در سفارش {self.order.id}"

    def get_cost(self):
        return self.price * self.quantity


# ----- مدل ۱۲ تا ۱۶ (بقیه مدل‌ها) -----
class BlogCategory(models.Model):
    name = models.CharField(max_length=100, verbose_name="نام دسته‌بندی")
    slug = models.SlugField(max_length=100, unique=True, verbose_name="اسلاگ")

    class Meta:
        verbose_name = 'دسته‌بندی بلاگ'
        verbose_name_plural = 'دسته‌بندی‌های بلاگ'

    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField(max_length=100, verbose_name="نام برچسب")
    slug = models.SlugField(max_length=100, unique=True, verbose_name="اسلاگ")

    class Meta:
        verbose_name = 'برچسب'
        verbose_name_plural = 'برچسب‌ها'

    def __str__(self):
        return self.name


class Post(models.Model):
    STATUS_CHOICES = (('draft', 'پیش‌نویس'), ('published', 'منتشر شده'),)
    title = models.CharField(max_length=200, verbose_name="عنوان")
    slug = models.SlugField(max_length=200, unique=True, verbose_name="اسلاگ")
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blog_posts', verbose_name="نویسنده")
    category = models.ForeignKey(BlogCategory, on_delete=models.SET_NULL, null=True, blank=True,
                                 verbose_name="دسته‌بندی")
    tags = models.ManyToManyField(Tag, blank=True, verbose_name="برچسب‌ها")
    content = models.TextField(verbose_name="محتوا")
    featured_image = models.ImageField(upload_to='blog/', verbose_name="تصویر شاخص", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft', verbose_name="وضعیت")

    class Meta:
        ordering = ('-created_at',)
        verbose_name = 'پست'
        verbose_name_plural = 'پست‌ها'

    def __str__(self):
        return self.title


class WishlistItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wishlist_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='wishlist_items')
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'product')
        ordering = ('-added_at',)
        verbose_name = 'آیتم علاقه‌مندی'
        verbose_name_plural = 'آیتم‌های علاقه‌مندی'

    def __str__(self):
        return f"{self.product.name} در علاقه‌مندی‌های {self.user.username}"


class PostComment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments', verbose_name="پست")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='post_comments', verbose_name="کاربر")
    content = models.TextField(verbose_name="متن نظر")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies',
                               verbose_name="پاسخ به")

    class Meta:
        ordering = ('created_at',)
        verbose_name = 'نظر بلاگ'
        verbose_name_plural = 'نظرات بلاگ'

    def __str__(self):
        return f"نظر توسط {self.user.username} برای {self.post.title}"


class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses', verbose_name="کاربر")
    first_name = models.CharField(max_length=100, verbose_name="نام")
    last_name = models.CharField(max_length=100, verbose_name="نام خانوادگی")
    phone = models.CharField(max_length=20, verbose_name="تلفن")
    address = models.TextField(verbose_name="آدرس کامل")
    postal_code = models.CharField(max_length=20, verbose_name="کد پستی")
    is_default = models.BooleanField(default=False, verbose_name="آدرس پیش‌فرض")

    class Meta:
        verbose_name = 'آدرس'
        verbose_name_plural = 'آدرس‌ها'
        ordering = ('-is_default',)

    def __str__(self):
        return f"آدرس {self.id} برای {self.user.username}"


# ----- مدل‌های ۱۷ و ۱۸: سیستم تیکت پشتیبانی -----
class Ticket(models.Model):
    STATUS_CHOICES = (
        ('open', 'باز'),
        ('pending', 'در حال بررسی'),
        ('closed', 'بسته شده'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tickets', verbose_name="کاربر")
    title = models.CharField(max_length=255, verbose_name="موضوع")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='open', verbose_name="وضعیت")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="آخرین بروزرسانی")

    class Meta:
        ordering = ('-updated_at',)
        verbose_name = 'تیکت پشتیبانی'
        verbose_name_plural = 'تیکت‌های پشتیبانی'

    def __str__(self):
        return f"تیکت #{self.id}: {self.title} ({self.user.username})"


class TicketMessage(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='messages', verbose_name="تیکت")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="ارسال کننده")
    message = models.TextField(verbose_name="متن پیام")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ارسال")

    class Meta:
        ordering = ('created_at',)
        verbose_name = 'پیام تیکت'
        verbose_name_plural = 'پیام‌های تیکت'

    def __str__(self):
        return f"پیام از {self.user.username} برای تیکت {self.ticket.id}"


# ----- مدل جدید ۱۹: اعضای خبرنامه -----
class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True, verbose_name="ایمیل")
    subscribed_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ عضویت")

    class Meta:
        verbose_name = 'عضو خبرنامه'
        verbose_name_plural = 'اعضای خبرنامه'

    def __str__(self):
        return self.email


# ----- مدل جدید ۲۰: پیام‌های تماس با ما -----
class ContactMessage(models.Model):
    name = models.CharField(max_length=100, verbose_name="نام")
    email = models.EmailField(verbose_name="ایمیل")
    subject = models.CharField(max_length=200, verbose_name="موضوع")
    message = models.TextField(verbose_name="متن پیام")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ارسال")
    is_read = models.BooleanField(default=False, verbose_name="خوانده شده")

    class Meta:
        ordering = ('-created_at',)
        verbose_name = 'پیام تماس با ما'
        verbose_name_plural = 'پیام‌های تماس با ما'

    def __str__(self):
        return f"پیام از {self.name} ({self.subject})"