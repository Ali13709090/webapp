# pages/views.py

from django.shortcuts import render, get_object_or_404, redirect
from .models import (
    Product, Order, OrderItem, Review, Brand, Post, BlogCategory, Tag,
    WishlistItem, PostComment, Address, ProductCategory, ProductTag, Banner, Coupon,
    ShippingMethod, Ticket, TicketMessage,
    NewsletterSubscriber, ContactMessage  # مدل‌های جدید اضافه شد
)
from .forms import (
    OrderCreateForm, ReviewForm, PostCommentForm, AddressForm, CouponApplyForm,
    TicketForm, TicketReplyForm,
    NewsletterForm, ContactForm  # فرم‌های جدید اضافه شد
)
from django.db.models import Q, F
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib import messages
from django.db import transaction
from django.urls import reverse
from django.http import JsonResponse, HttpResponse  # HttpResponse اضافه شد
from django.template.defaultfilters import truncatechars
from django.utils import timezone
from decimal import Decimal
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.db import IntegrityError  # برای خبرنامه


# ----- تابع کمکی (بدون تغییر) -----
def get_wishlist_ids(user):
    if user.is_authenticated:
        return list(WishlistItem.objects.filter(user=user).values_list('product__id', flat=True))
    return []


# ----- ویو ۱: صفحه اصلی (بدون تغییر) -----
def home_page_view(request):
    hero_banners = Banner.objects.filter(is_active=True, position='hero')
    featured_products_slider = Product.objects.filter(is_featured=True, stock__gt=0)[:10]
    mid_page_banners = Banner.objects.filter(is_active=True, position='mid')
    tab_featured = Product.objects.filter(is_featured=True, stock__gt=0)[:10]
    tab_newest = Product.objects.filter(stock__gt=0).order_by('-id')[:10]
    tab_discounted = Product.objects.filter(
        stock__gt=0,
        old_price__isnull=False,
        old_price__gt=F('price')
    ).order_by('-id')[:10]

    context = {
        'hero_banners': hero_banners,
        'featured_products_slider': featured_products_slider,
        'mid_page_banners': mid_page_banners,
        'tab_featured_products': tab_featured,
        'tab_newest_products': tab_newest,
        'tab_discounted_products': tab_discounted,
        'wishlist_ids': get_wishlist_ids(request.user),
    }
    return render(request, 'home.html', context)


# ----- ویو ۲: صفحه همه محصولات (بدون تغییر) -----
def products_page_view(request):
    all_products = Product.objects.filter(stock__gt=0).order_by('-id')
    all_product_tags = ProductTag.objects.all()
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    brand_slug = request.GET.get('brand')
    category_slug = request.GET.get('category')
    tag_slug = request.GET.get('tag')
    only_discounted = request.GET.get('only_discounted')
    sort_by = request.GET.get('sort', '-id')

    if min_price and min_price.isdigit():
        all_products = all_products.filter(price__gte=min_price)
    if max_price and max_price.isdigit():
        all_products = all_products.filter(price__lte=max_price)
    if brand_slug and brand_slug != 'all':
        all_products = all_products.filter(brand__slug=brand_slug)
    if category_slug and category_slug != 'all':
        try:
            category = ProductCategory.objects.get(slug=category_slug)
            category_ids = [category.id] + list(category.children.all().values_list('id', flat=True))
            all_products = all_products.filter(category__id__in=category_ids)
        except ProductCategory.DoesNotExist:
            all_products = Product.objects.none()
    if tag_slug and tag_slug != 'all':
        all_products = all_products.filter(tags__slug=tag_slug)

    if only_discounted:
        all_products = all_products.filter(old_price__isnull=False, old_price__gt=F('price'))

    if sort_by == 'price_asc':
        all_products = all_products.order_by('price')
    elif sort_by == 'price_desc':
        all_products = all_products.order_by('-price')
    else:
        all_products = all_products.order_by('-id')

    context = {
        'products_list': all_products,
        'product_tags': all_product_tags,
        'min_price_val': min_price,
        'max_price_val': max_price,
        'selected_brand': brand_slug,
        'selected_category': category_slug,
        'selected_tag': tag_slug,
        'selected_sort': sort_by,
        'only_discounted_val': only_discounted,
        'wishlist_ids': get_wishlist_ids(request.user),
    }
    return render(request, 'products.html', context)


# ----- ویو ۳: درباره ما (بدون تغییر) -----
def about_page_view(request):
    return render(request, 'about.html')


# ----- ویو ۴: صفحه جزئیات محصول (بدون تغییر) -----
def product_detail_view(request, pk):
    product = get_object_or_404(Product, pk=pk)
    reviews = product.reviews.all().order_by('-created_at')
    related_products = Product.objects.none()
    if product.category:
        related_products = Product.objects.filter(category=product.category, stock__gt=0).exclude(pk=pk)[:4]
    if not related_products.exists() and product.brand:
        related_products = Product.objects.filter(brand=product.brand, stock__gt=0).exclude(pk=pk)[:4]

    review_form = None
    show_review_form = False

    if request.user.is_authenticated:
        has_reviewed = Review.objects.filter(user=request.user, product=product).exists()
        if not has_reviewed:
            show_review_form = True

    if request.method == 'POST':
        if show_review_form and 'submit_review' in request.POST:
            review_form = ReviewForm(request.POST)
            if review_form.is_valid():
                has_purchased = Order.objects.filter(user=request.user, paid=True, items__product=product).exists()
                new_review = review_form.save(commit=False)
                new_review.product = product
                new_review.user = request.user
                new_review.is_buyer = has_purchased
                new_review.save()
                messages.success(request, 'نظر شما با موفقیت ثبت شد.')
                return redirect('product_detail', pk=product.pk)
    else:
        if show_review_form:
            review_form = ReviewForm()

    context = {
        'product': product,
        'reviews': reviews,
        'review_form': review_form,
        'show_review_form': show_review_form,
        'wishlist_ids': get_wishlist_ids(request.user),
        'related_products': related_products,
    }
    return render(request, 'product_detail.html', context)


# ----- ویو ۵: ثبت نام (signup) (توسط allauth جایگزین شده اما نگه می‌داریم) -----
def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    context = {'form': form}
    return render(request, 'registration/signup.html', context)


# ----- ویو ۶ تا ۹ (cart) (بدون تغییر) -----
def add_to_cart_view(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart = request.session.get('cart', {})
    product_id = str(product.pk)
    new_quantity = cart.get(product_id, 0) + 1
    if new_quantity > product.stock:
        messages.error(request, f'متأسفانه! موجودی «{product.name}» کافی نیست (فقط {product.stock} عدد موجود است).')
        return redirect(request.META.get('HTTP_REFERER', 'home'))
    cart[product_id] = new_quantity
    request.session['cart'] = cart
    messages.success(request, f'«{product.name}» به سبد خرید اضافه شد.')
    return redirect('cart_detail')


def cart_detail_view(request):
    cart = request.session.get('cart', {})
    product_ids = cart.keys()
    products_in_cart = Product.objects.filter(pk__in=product_ids)
    subtotal = 0
    cart_items = []
    for product in products_in_cart:
        quantity = cart[str(product.pk)]
        item_total_price = product.price * quantity
        cart_items.append({
            'product': product,
            'quantity': quantity,
            'total_price': item_total_price,
        })
        subtotal += item_total_price
    coupon_id = request.session.get('coupon_id')
    coupon = None
    discount_amount = 0
    final_total = subtotal
    if coupon_id:
        try:
            coupon = Coupon.objects.get(id=coupon_id, active=True,
                                        valid_from__lte=timezone.now(),
                                        valid_to__gte=timezone.now())
            discount_amount = (subtotal * Decimal(coupon.discount / 100))
            final_total = subtotal - discount_amount
        except Coupon.DoesNotExist:
            request.session['coupon_id'] = None
            messages.error(request, 'کد تخفیف نامعتبر است.')
    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'coupon': coupon,
        'discount_amount': discount_amount,
        'final_total': final_total,
        'coupon_apply_form': CouponApplyForm(),
    }
    return render(request, 'cart_detail.html', context)


def remove_from_cart_view(request, pk):
    cart = request.session.get('cart', {})
    product_id = str(pk)
    if product_id in cart:
        del cart[product_id]
        request.session['cart'] = cart
    if 'coupon_id' in request.session:
        request.session['coupon_id'] = None
        messages.info(request, 'کد تخفیف حذف شد. لطفاً دوباره اعمال کنید.')
    return redirect('cart_detail')


@require_POST
def update_cart_view(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart = request.session.get('cart', {})
    product_id = str(pk)
    try:
        quantity = int(request.POST.get('quantity', 1))
    except ValueError:
        quantity = 1
    if quantity > product.stock:
        messages.error(request, f'موجودی «{product.name}» کافی نیست (فقط {product.stock} عدد موجود است).')
        cart[product_id] = product.stock
        request.session['cart'] = cart
        return redirect('cart_detail')
    if quantity > 0:
        cart[product_id] = quantity
    else:
        if product_id in cart:
            del cart[product_id]
    if 'coupon_id' in request.session:
        request.session['coupon_id'] = None
        messages.info(request, 'کد تخفیف حذف شد. لطفاً دوباره اعمال کنید.')
    request.session['cart'] = cart
    return redirect('cart_detail')


# ----- ویو ۱۰: تسویه حساب (Checkout) (بدون تغییر) -----
@login_required
def checkout_view(request):
    cart = request.session.get('cart', {})
    if not cart:
        messages.error(request, 'سبد خرید شما خالی است.')
        return redirect('cart_detail')

    user_addresses = Address.objects.filter(user=request.user)
    shipping_methods = ShippingMethod.objects.filter(is_active=True)
    products_in_cart = Product.objects.filter(pk__in=cart.keys())

    subtotal = 0
    for product in products_in_cart:
        quantity_in_cart = cart[str(product.pk)]
        if quantity_in_cart > product.stock:
            messages.error(request, f'موجودی «{product.name}» تمام شده (موجودی فعلی: {product.stock}).')
            return redirect('cart_detail')
        subtotal += product.price * quantity_in_cart

    coupon = None
    discount_amount = 0

    coupon_id = request.session.get('coupon_id')
    if coupon_id:
        try:
            coupon = Coupon.objects.get(id=coupon_id, active=True,
                                        valid_from__lte=timezone.now(),
                                        valid_to__gte=timezone.now())
            discount_amount = (subtotal * Decimal(coupon.discount / 100))
        except Coupon.DoesNotExist:
            request.session['coupon_id'] = None

    final_total_before_shipping = subtotal - discount_amount

    if request.method == 'POST':
        selected_address_id = request.POST.get('selected_address')
        selected_shipping_id = request.POST.get('selected_shipping')

        if not selected_address_id:
            messages.error(request, 'لطفاً یک آدرس را برای ارسال انتخاب کنید.')
            return redirect('checkout')

        if not selected_shipping_id:
            messages.error(request, 'لطفاً یک روش ارسال را انتخاب کنید.')
            return redirect('checkout')

        try:
            selected_address = Address.objects.get(id=selected_address_id, user=request.user)
            selected_shipping = ShippingMethod.objects.get(id=selected_shipping_id, is_active=True)
        except Address.DoesNotExist:
            messages.error(request, 'آدرس انتخاب شده نامعتبر است.')
            return redirect('checkout')
        except ShippingMethod.DoesNotExist:
            messages.error(request, 'روش ارسال انتخاب شده نامعتبر است.')
            return redirect('checkout')

        shipping_cost = selected_shipping.cost
        grand_total = final_total_before_shipping + shipping_cost

        try:
            with transaction.atomic():
                order = Order.objects.create(
                    user=request.user,
                    first_name=selected_address.first_name,
                    last_name=selected_address.last_name,
                    phone=selected_address.phone,
                    address=selected_address.address,
                    postal_code=selected_address.postal_code,
                    total_price=grand_total,
                    coupon=coupon,
                    discount=coupon.discount if coupon else 0,
                    shipping_method=selected_shipping.name,
                    shipping_cost=shipping_cost
                )

                products_to_update = []
                for product in products_in_cart:
                    quantity = cart[str(product.pk)]
                    if quantity > product.stock:
                        raise Exception(f"موجودی {product.name} در لحظه ثبت تمام شد.")

                    OrderItem.objects.create(
                        order=order, product=product, price=product.price, quantity=quantity
                    )

                    product.stock -= quantity
                    products_to_update.append(product)

                Product.objects.bulk_update(products_to_update, ['stock'])

                request.session['cart'] = {}
                request.session['coupon_id'] = None

                try:
                    subject = f'سفارش شما در گالری رز ثبت شد (شماره {order.id})'
                    email_context = {'order': order}
                    html_message = render_to_string('email/order_confirmation.html', email_context)
                    plain_message = strip_tags(html_message)
                    from_email = 'support@galleryrose.com'
                    to = request.user.email

                    if to:
                        send_mail(subject, plain_message, from_email, [to], html_message=html_message)
                except Exception as e:
                    print(f"Error sending email for order {order.id}: {e}")

        except Exception as e:
            messages.error(request, f'خطا در ثبت سفارش: {e}')
            return redirect('cart_detail')

        messages.success(request, 'سفارش شما با موفقیت ثبت شد.')
        return redirect('order_detail', order_id=order.id)

    else:
        context = {
            'addresses': user_addresses,
            'shipping_methods': shipping_methods,
            'address_form': AddressForm(),
            'subtotal': subtotal,
            'discount_amount': discount_amount,
            'final_total_before_shipping': final_total_before_shipping,
            'coupon': coupon,
        }
        return render(request, 'checkout.html', context)


# ----- ویو ۱۲ (داشبورد) (بدون تغییر) -----
@login_required
def dashboard_view(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    context = {'orders': orders}
    return render(request, 'dashboard/dashboard.html', context)


# ----- ویو ۱۳ (جست‌وجو) (بدون تغییر) -----
def search_view(request):
    query = request.GET.get('q', '')
    if query:
        results = Product.objects.filter(Q(name__icontains=query) | Q(description__icontains=query))
    else:
        results = Product.objects.none()
    context = {
        'products_list': results,
        'query': query,
        'wishlist_ids': get_wishlist_ids(request.user),
    }
    return render(request, 'search_results.html', context)


# ----- ویو ۱۴ (بلاگ لیست) (بدون تغییر) -----
def post_list_view(request):
    post_list = Post.objects.filter(status='published').order_by('-created_at')
    category_slug = request.GET.get('category')
    tag_slug = request.GET.get('tag')
    if category_slug:
        post_list = post_list.filter(category__slug=category_slug)
    if tag_slug:
        post_list = post_list.filter(tags__slug=tag_slug)
    paginator = Paginator(post_list, 3)
    page_number = request.GET.get('page')
    try:
        posts = paginator.page(page_number)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)
    context = {
        'posts': posts,
        'selected_category': category_slug,
        'selected_tag': tag_slug,
    }
    return render(request, 'blog/blog_list.html', context)


# ----- ویو ۱۵ (بلاگ جزئیات) (بدون تغییر) -----
def post_detail_view(request, slug):
    post = get_object_or_404(Post, slug=slug, status='published')
    comments = post.comments.filter(parent=None).order_by('created_at')
    comment_form = None
    if request.method == 'POST':
        if request.user.is_authenticated:
            comment_form = PostCommentForm(request.POST)
            if comment_form.is_valid():
                new_comment = comment_form.save(commit=False)
                new_comment.post = post
                new_comment.user = request.user
                parent_id = request.POST.get('parent')
                if parent_id:
                    try:
                        parent_comment = PostComment.objects.get(id=parent_id)
                        new_comment.parent = parent_comment
                    except PostComment.DoesNotExist:
                        pass
                new_comment.save()
                messages.success(request, 'نظر شما با موفقیت ثبت شد.')
                return redirect('post_detail', slug=post.slug)
        else:
            messages.error(request, 'برای ثبت نظر باید وارد شوید.')
            return redirect('login')
    if request.user.is_authenticated:
        comment_form = PostCommentForm()
    context = {
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
    }
    return render(request, 'blog/blog_detail.html', context)


# ----- ویو ۱۶ (Wishlist) (بدون تغییر) -----
@login_required
def wishlist_view(request):
    wishlist_items = WishlistItem.objects.filter(user=request.user)
    products = [item.product for item in wishlist_items]
    context = {
        'products_list': products,
        'wishlist_ids': get_wishlist_ids(request.user),
    }
    return render(request, 'wishlist.html', context)


# ----- ویو ۱۷ (toggle_wishlist_view) (حذف شد، با async جایگزین می‌شود) -----


# ----- ویو ۱۸ تا ۲۱ (Address) (بدون تغییر) -----
@login_required
def address_list_view(request):
    addresses = Address.objects.filter(user=request.user)
    context = {'addresses': addresses}
    return render(request, 'dashboard/address_list.html', context)


@login_required
def address_add_view(request):
    if request.method == 'POST':
        form = AddressForm(request.POST)
        if form.is_valid():
            address = form.save(commit=False)
            address.user = request.user
            if address.is_default:
                with transaction.atomic():
                    Address.objects.filter(user=request.user, is_default=True).update(is_default=False)
                    address.save()
            else:
                address.save()
            messages.success(request, 'آدرس جدید با موفقیت اضافه شد.')
            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
            return redirect('address_list')
    else:
        form = AddressForm()
    context = {
        'form': form,
        'form_title': 'افزودن آدرس جدید'
    }
    return render(request, 'dashboard/address_form.html', context)


@login_required
def address_edit_view(request, pk):
    address = get_object_or_404(Address, pk=pk, user=request.user)
    if request.method == 'POST':
        form = AddressForm(request.POST, instance=address)
        if form.is_valid():
            address = form.save(commit=False)
            if address.is_default:
                with transaction.atomic():
                    Address.objects.filter(user=request.user, is_default=True).exclude(pk=pk).update(is_default=False)
                    address.save()
            else:
                address.save()
            messages.success(request, 'آدرس با موفقیت ویرایش شد.')
            return redirect('address_list')
    else:
        form = AddressForm(instance=address)
    context = {
        'form': form,
        'form_title': 'ویرایش آدرس'
    }
    return render(request, 'dashboard/address_form.html', context)


@login_required
def address_delete_view(request, pk):
    address = get_object_or_404(Address, pk=pk, user=request.user)
    if request.method == 'POST':
        address.delete()
        messages.success(request, 'آدرس با موفقیت حذف شد.')
        return redirect('address_list')
    return redirect('address_list')


# ----- ویو ۲۲ (Live Search) (بدون تغییر) -----
def live_search_view(request):
    query = request.GET.get('q', '')
    if len(query) < 2:
        return JsonResponse({'products': []})
    results = Product.objects.filter(
        Q(name__icontains=query) |
        Q(brand__name__icontains=query) |
        Q(category__name__icontains=query)
    ).filter(stock__gt=0)[:5]
    products_data = []
    for product in results:
        image_url = product.main_image.url if product.main_image else ''
        products_data.append({
            'name': truncatechars(product.name, 40),
            'url': reverse('product_detail', args=[product.pk]),
            'image': image_url,
            'price': f"{product.price:,.0f} تومان"
        })
    return JsonResponse({'products': products_data})


# ----- ویو ۲۳ (Coupon) (بدون تغییر) -----
@require_POST
def coupon_apply_view(request):
    now = timezone.now()
    form = CouponApplyForm(request.POST)
    if form.is_valid():
        code = form.cleaned_data['code']
        try:
            coupon = Coupon.objects.get(
                code__iexact=code,
                valid_from__lte=now,
                valid_to__gte=now,
                active=True
            )
            request.session['coupon_id'] = coupon.id
            messages.success(request, f'کد تخفیف «{coupon.code}» با موفقیت اعمال شد.')
        except Coupon.DoesNotExist:
            request.session['coupon_id'] = None
            messages.error(request, 'کد تخفیف نامعتبر یا منقضی شده است.')
    return redirect('cart_detail')


# ----- ویو ۲۴ (Order Detail) (بدون تغییر) -----
@login_required
def order_detail_view(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    subtotal = order.get_subtotal()
    discount_amount = order.get_discount_amount()
    shipping_cost = order.shipping_cost

    context = {
        'order': order,
        'subtotal': subtotal,
        'discount_amount': discount_amount,
        'shipping_cost': shipping_cost,
    }
    return render(request, 'dashboard/order_detail.html', context)


# ----- ویو ۲۵: صفحه نظرات من (بدون تغییر) -----
@login_required
def my_reviews_view(request):
    reviews = request.user.reviews.all().order_by('-created_at')
    context = {
        'reviews': reviews
    }
    return render(request, 'dashboard/my_reviews.html', context)


# ----- ویو ۲۶: لیست تیکت‌ها (بدون تغییر) -----
@login_required
def ticket_list_view(request):
    tickets = Ticket.objects.filter(user=request.user)
    context = {
        'tickets': tickets
    }
    return render(request, 'dashboard/ticket_list.html', context)


# ----- ویو ۲۷: ایجاد تیکت (بدون تغییر) -----
@login_required
def ticket_create_view(request):
    if request.method == 'POST':
        form = TicketForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                new_ticket = form.save(commit=False)
                new_ticket.user = request.user
                new_ticket.save()

                TicketMessage.objects.create(
                    ticket=new_ticket,
                    user=request.user,
                    message=form.cleaned_data['message']
                )
            messages.success(request, 'تیکت شما با موفقیت ایجاد شد.')
            return redirect('ticket_detail', ticket_id=new_ticket.id)
    else:
        form = TicketForm()

    context = {
        'form': form
    }
    return render(request, 'dashboard/ticket_create.html', context)


# ----- ویو ۲۸: جزئیات تیکت (و ارسال پاسخ) (بدون تغییر) -----
@login_required
def ticket_detail_view(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id, user=request.user)

    if request.method == 'POST':
        form = TicketReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.ticket = ticket
            reply.user = request.user
            reply.save()

            if ticket.status == 'closed':
                ticket.status = 'pending'
            else:
                ticket.status = 'open'
            ticket.save()

            messages.success(request, 'پاسخ شما با موفقیت ثبت شد.')
            return redirect('ticket_detail', ticket_id=ticket.id)
    else:
        form = TicketReplyForm()

    messages_list = ticket.messages.all().order_by('created_at')
    context = {
        'ticket': ticket,
        'messages_list': messages_list,
        'reply_form': form
    }
    return render(request, 'dashboard/ticket_detail.html', context)


# ----- ویو ۲۹: صفحه تماس با ما (بدون تغییر) -----
def contact_view(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            contact_message = form.save()
            subject = f"پیام تماس با ما جدید از {contact_message.name}: {contact_message.subject}"
            message_body = f"نام: {contact_message.name}\nایمیل: {contact_message.email}\nموضوع: {contact_message.subject}\n---\nپیام:\n{contact_message.message}"
            send_mail(subject, message_body, 'contact_form@galleryrose.com', ['admin@galleryrose.com'])
            messages.success(request, 'پیام شما با موفقیت ارسال شد. به زودی با شما تماس خواهیم گرفت.')
            return redirect('contact')
    else:
        form = ContactForm()

    context = {
        'form': form
    }
    return render(request, 'contact.html', context)


# ----- ویو ۳۰: صفحه سوالات متداول (بدون تغییر) -----
def faq_view(request):
    return render(request, 'faq.html')


# ----- ویو ۳۱: صفحه قوانین و مقررات (بدون تغییر) -----
def terms_view(request):
    return render(request, 'terms.html')


# ----- ویو ۳۲: ثبت‌نام در خبرنامه (بدون تغییر) -----
@require_POST
def newsletter_signup_view(request):
    form = NewsletterForm(request.POST)
    if form.is_valid():
        try:
            form.save()
            messages.success(request, 'ایمیل شما با موفقیت در خبرنامه ثبت شد.')
        except IntegrityError:
            messages.warning(request, 'این ایمیل قبلاً در خبرنامه ثبت شده است.')
    else:
        messages.error(request, 'لطفاً یک ایمیل معتبر وارد کنید.')

    return redirect(request.META.get('HTTP_REFERER', 'home'))


# ----- ویو ۳۳ (toggle_compare_list_view) (حذف شد) -----
# (ویو قدیمی حذف شد)

# ----- ویو ۳۴: صفحه مقایسه محصولات (بدون تغییر) -----
def compare_products_view(request):
    compare_list_ids = request.session.get('compare_list', [])
    products = Product.objects.filter(pk__in=compare_list_ids)

    context = {
        'products': products
    }
    return render(request, 'compare.html', context)


# ----- ویو جدید ۳۵: AJAX Toggle Wishlist -----
@require_POST
@login_required
def async_toggle_wishlist_view(request, pk):
    # بررسی می‌کند که آیا درخواست AJAX است یا خیر
    if not request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return HttpResponse(status=400)  # Bad Request

    product = get_object_or_404(Product, pk=pk)
    item, created = WishlistItem.objects.get_or_create(user=request.user, product=product)

    if not created:
        item.delete()
        return JsonResponse({
            'status': 'success',
            'action': 'removed',
            'type': 'info',
            'message': f'«{product.name}» از علاقه‌مندی‌ها حذف شد.'
        })
    else:
        return JsonResponse({
            'status': 'success',
            'action': 'added',
            'type': 'success',
            'message': f'«{product.name}» به علاقه‌مندی‌ها اضافه شد!'
        })


# ----- ویو جدید ۳۶: AJAX Toggle Compare -----
@require_POST
def async_toggle_compare_list_view(request, pk):
    if not request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return HttpResponse(status=400)

    product = get_object_or_404(Product, pk=pk)
    compare_list = request.session.get('compare_list', [])

    if pk in compare_list:
        compare_list.remove(pk)
        action = 'removed'
        message_type = 'info'
        message = f'«{product.name}» از لیست مقایسه حذف شد.'
    else:
        if len(compare_list) >= 4:
            return JsonResponse({
                'status': 'error',
                'message': 'شما تنها می‌توانید ۴ محصول را همزمان مقایسه کنید.',
                'type': 'warning'
            })
        else:
            compare_list.append(pk)
            action = 'added'
            message_type = 'success'
            message = f'«{product.name}» به لیست مقایسه اضافه شد.'

    request.session['compare_list'] = compare_list
    return JsonResponse({
        'status': 'success',
        'action': action,
        'type': message_type,
        'message': message,
        'count': len(compare_list)  # شمارنده جدید را برمی‌گردانیم
    })