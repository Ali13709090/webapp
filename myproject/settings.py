# myproject/settings.py

from pathlib import Path
import os
from django.contrib.messages import constants as messages

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'django-insecure-a1y4zevcac^a&yf%xnesv(w_+gy&urh1#v$eqi)m6tv_1h@5!6'
DEBUG = True
ALLOWED_HOSTS = []

# ----------------------------------
# Application definition
# ----------------------------------
INSTALLED_APPS = [
    'pages.apps.PagesConfig',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # ------ برنامه‌های جدید ALLAUTH ------
    'django.contrib.sites',  # پیش‌نیاز
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'allauth.socialaccount.providers.google',  # provider گوگل
    # ----------------------------------
]

# ------ شناسه سایت (جدید) ------
# این برای allauth الزامی است
SITE_ID = 1
# -----------------------------

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    # ------ میدل‌ور جدید ALLAUTH ------
    "allauth.account.middleware.AccountMiddleware",
    # --------------------------------
]

ROOT_URLCONF = 'myproject.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'pages.context_processors.global_context_processor',
            ],
        },
    },
]

WSGI_APPLICATION = 'myproject.wsgi.application'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# ------ بک‌اند احراز هویت (جدید) ------
# این به جنگو می‌گوید که هم از روش ورود عادی و هم از allauth استفاده کند
AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',  # برای ورود با یوزر/پسورد فعلی
    'allauth.account.auth_backends.AuthenticationBackend',  # برای allauth
]
# ------------------------------------


# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator', },
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', },
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator', },
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator', },
]

# Internationalization
LANGUAGE_CODE = 'fa-ir'
TIME_ZONE = 'Asia/Tehran'
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static', ]

# Media files
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Redirect URLs
# (allauth از این تنظیمات استفاده خواهد کرد)
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/'

# Message Tags
MESSAGE_TAGS = {
    messages.DEBUG: 'alert-secondary',
    messages.INFO: 'bg-info text-dark',
    messages.SUCCESS: 'bg-success text-white',
    messages.WARNING: 'bg-warning text-dark',
    messages.ERROR: 'bg-danger text-white',
}

# تنظیمات ایمیل (برای تست)
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
DEFAULT_FROM_EMAIL = 'support@galleryrose.com'

# ------ تنظیمات جدید ALLAUTH (اصلاح شده برای رفع هشدارها) ------

# به جای ACCOUNT_AUTHENTICATION_METHOD = 'username_email'
# این روش جدید است و هشدار را رفع می‌کند
ACCOUNT_LOGIN_METHODS = {'username', 'email'}

# تنظیمات منسوخ شده (deprecated) حذف شدند.
# allauth به صورت پیش‌فرض ایمیل و نام کاربری را الزامی می‌داند.

ACCOUNT_EMAIL_VERIFICATION = 'optional'  # تایید ایمیل اختیاری باشد
ACCOUNT_LOGOUT_ON_GET = False  # برای امنیت، خروج فقط با متد POST انجام شود

# تنظیمات provider گوگل (بدون تغییر)
SOCIALACCOUNT_PROVIDERS = {
    'google': {
        'SCOPE': [
            'profile',
            'email',
        ],
        'AUTH_PARAMS': {
            'access_type': 'online',
        },
        'OAUTH_PKCE_ENABLED': True,
    }
}
# ------ پایان تنظیمات ALLAUTH ------