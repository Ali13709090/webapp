# myproject/urls.py

from django.contrib import admin
from django.urls import path, include
from django.contrib.auth.views import LoginView, LogoutView
from pages import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', views.home_page_view, name='home'),
    path('products/', views.products_page_view, name='products'),
    path('about/', views.about_page_view, name='about'),
    path('product/<int:pk>/', views.product_detail_view, name='product_detail'),
    path('contact-us/', views.contact_view, name='contact'),
    path('faq/', views.faq_view, name='faq'),
    path('terms/', views.terms_view, name='terms'),
    path('newsletter/signup/', views.newsletter_signup_view, name='newsletter_signup'),

    # Auth (بخش ورود/ثبت‌نام فعلی شما)
    # (توجه: login و signup شما دیگر استفاده نمی‌شوند، allauth جایگزین شده)
    path('signup/', views.signup_view, name='signup'),
    path('login/',
         LoginView.as_view(template_name='registration/login.html'),
         name='login'),

    # Cart
    path('add-to-cart/<int:pk>/', views.add_to_cart_view, name='add_to_cart'),
    path('cart/', views.cart_detail_view, name='cart_detail'),
    path('remove-from-cart/<int:pk>/', views.remove_from_cart_view, name='remove_from_cart'),
    path('update-cart/<int:pk>/', views.update_cart_view, name='update_cart'),
    path('cart/apply-coupon/', views.coupon_apply_view, name='coupon_apply'),

    # Checkout
    path('checkout/', views.checkout_view, name='checkout'),

    # Dashboard
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('dashboard/order/<int:order_id>/', views.order_detail_view, name='order_detail'),
    path('dashboard/addresses/', views.address_list_view, name='address_list'),
    path('dashboard/addresses/add/', views.address_add_view, name='address_add'),
    path('dashboard/addresses/edit/<int:pk>/', views.address_edit_view, name='address_edit'),
    path('dashboard/addresses/delete/<int:pk>/', views.address_delete_view, name='address_delete'),
    path('dashboard/my-reviews/', views.my_reviews_view, name='my_reviews'),
    path('dashboard/tickets/', views.ticket_list_view, name='ticket_list'),
    path('dashboard/tickets/new/', views.ticket_create_view, name='ticket_create'),
    path('dashboard/tickets/<int:ticket_id>/', views.ticket_detail_view, name='ticket_detail'),

    # Search
    path('search/', views.search_view, name='search'),
    path('live-search/', views.live_search_view, name='live_search'),

    # Blog
    path('blog/', views.post_list_view, name='post_list'),
    path('blog/<slug:slug>/', views.post_detail_view, name='post_detail'),

    # Wishlist
    path('wishlist/', views.wishlist_view, name='wishlist'),
    # (URL همگام قبلی حذف می‌شود)
    # path('wishlist/toggle/<int:pk>/', views.toggle_wishlist_view, name='toggle_wishlist'),

    # Compare
    path('compare/', views.compare_products_view, name='compare_products'),
    # (URL همگام قبلی حذف می‌شود)
    # path('compare/toggle/<int:pk>/', views.toggle_compare_list_view, name='toggle_compare_list'),

    # ----- آدرس‌های جدید AJAX (برای رفع باگ اسکرول) -----
    path('async/toggle-wishlist/<int:pk>/', views.async_toggle_wishlist_view, name='async_toggle_wishlist'),
    path('async/toggle-compare/<int:pk>/', views.async_toggle_compare_list_view, name='async_toggle_compare'),

    # آدرس‌های ALLAUTH
    path('accounts/', include('allauth.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])