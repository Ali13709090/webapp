# pages/context_processors.py

from .models import ProductCategory, BlogCategory, Tag, Brand
from .forms import NewsletterForm  # فرم خبرنامه اضافه شد


def global_context_processor(request):
    """
    این پردازشگر، داده‌های مشترک بین تمام صفحات
    (مثل دسته‌بندی‌ها برای هدر) را به context اضافه می‌کند.
    """

    # واکشی لیست مقایسه از سشن
    compare_list = request.session.get('compare_list', [])

    return {
        'all_product_categories': ProductCategory.objects.filter(parent=None),
        'all_blog_categories': BlogCategory.objects.all(),
        'all_tags': Tag.objects.all(),
        'all_brands': Brand.objects.all(),

        # آیتم‌های جدید برای این مرحله
        'newsletter_form': NewsletterForm(),
        'compare_list_ids': compare_list,
        'compare_list_count': len(compare_list),
    }