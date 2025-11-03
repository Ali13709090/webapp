# pages/forms.py

from django import forms
from .models import (
    Order, Review, PostComment, Address, Ticket, TicketMessage,
    NewsletterSubscriber, ContactMessage # مدل‌های جدید اضافه شد
)

# ... (فرم‌های قبلی ۱ تا ۷ بدون تغییر) ...

# فرم سفارش (بدون تغییر)
class OrderCreateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['first_name', 'last_name', 'phone', 'address', 'postal_code']
        labels = {
            'first_name': 'نام',
            'last_name': 'نام خانوادگی',
            'phone': 'تلفن همراه',
            'address': 'آدرس کامل',
            'postal_code': 'کد پستی',
        }

# ----- فرم ۲: ثبت نظر محصول (Review) (بدون تغییر) -----
RATING_CHOICES = (
    (5, '★★★★★ (عالی)'),
    (4, '★★★★☆ (خوب)'),
    (3, '★★★☆☆ (متوسط)'),
    (2, '★★☆☆☆ (بد نیست)'),
    (1, '★☆☆☆☆ (بد)'),
)

class ReviewForm(forms.ModelForm):
    rating = forms.ChoiceField(
        choices=RATING_CHOICES,
        label="امتیاز شما",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        labels = {
            'comment': 'دیدگاه شما',
        }
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
        }

# ----- فرم ۳: ثبت نظر بلاگ (PostComment) (بدون تغییر) -----
class PostCommentForm(forms.ModelForm):
    parent = forms.ModelChoiceField(
        queryset=PostComment.objects.all(),
        widget=forms.HiddenInput(),
        required=False
    )
    class Meta:
        model = PostComment
        fields = ['content', 'parent']
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 4,
                'class': 'form-control',
                'placeholder': 'نظر خود را اینجا بنویسید...'
            }),
        }
        labels = {
            'content': 'دیدگاه شما',
        }

# ----- فرم ۴: فرم آدرس (AddressForm) (بدون تغییر) -----
class AddressForm(forms.ModelForm):
    class Meta:
        model = Address
        fields = ['first_name', 'last_name', 'phone', 'address', 'postal_code', 'is_default']
        labels = {
            'first_name': 'نام',
            'last_name': 'نام خانوادگی',
            'phone': 'تلفن همراه',
            'address': 'آدرس کامل',
            'postal_code': 'کد پستی',
            'is_default': 'انتخاب به عنوان آدرس پیش‌فرض',
        }
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'type': 'tel'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'postal_code': forms.TextInput(attrs={'class': 'form-control'}),
            'is_default': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

# ----- فرم ۵: فرم اعمال کوپن (CouponApplyForm) (بدون تغییر) -----
class CouponApplyForm(forms.Form):
    code = forms.CharField(label="کد تخفیف", widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'کد تخفیف را وارد کنید'
    }))

# ----- فرم ۶: فرم ایجاد تیکت (بدون تغییر) -----
class TicketForm(forms.ModelForm):
    message = forms.CharField(
        label="پیام شما",
        widget=forms.Textarea(attrs={'rows': 5, 'class': 'form-control'}),
        required=True
    )
    class Meta:
        model = Ticket
        fields = ['title', 'message']
        labels = {
            'title': 'موضوع تیکت',
        }
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
        }

# ----- فرم ۷: فرم پاسخ به تیکت (بدون تغییر) -----
class TicketReplyForm(forms.ModelForm):
    class Meta:
        model = TicketMessage
        fields = ['message']
        labels = {
            'message': 'پاسخ شما',
        }
        widgets = {
            'message': forms.Textarea(attrs={
                'rows': 4,
                'class': 'form-control',
                'placeholder': 'پاسخ خود را اینجا بنویسید...'
            }),
        }

# ----- فرم جدید ۸: فرم خبرنامه -----
class NewsletterForm(forms.ModelForm):
    class Meta:
        model = NewsletterSubscriber
        fields = ['email']
        widgets = {
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'ایمیل خود را وارد کنید...',
                'aria-label': 'ایمیل برای خبرنامه',
                'aria-describedby': 'newsletter-btn'
            })
        }
        labels = {
            'email': ''
        }

# ----- فرم جدید ۹: فرم تماس با ما -----
class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'subject', 'message']
        labels = {
            'name': 'نام شما',
            'email': 'ایمیل شما',
            'subject': 'موضوع',
            'message': 'متن پیام',
        }
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'subject': forms.TextInput(attrs={'class': 'form-control'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
        }