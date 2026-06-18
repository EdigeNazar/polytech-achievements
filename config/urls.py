from django.contrib import admin
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth.views import LoginView

from portfolio.forms import DomainAuthenticationForm


urlpatterns = [
    path('admin/', admin.site.urls),
    path(
        'accounts/login/',
        LoginView.as_view(authentication_form=DomainAuthenticationForm),
        name='login',
    ),
    path('accounts/', include('django.contrib.auth.urls')),
    path('', include('portfolio.urls')),
]

if settings.DEBUG:
    urlpatterns += staticfiles_urlpatterns()
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
