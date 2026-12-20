from django.contrib import admin
from django.urls import path, include
from pages import views as pages_views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('pages/', include('pages.urls', namespace='pages')),
    path("auth/registration/", pages_views.registration, name="registration"),
    # начало адреса
    path("auth/", include("django.contrib.auth.urls")),
    path('', include('blog.urls', namespace='blog')),
]
# В режиме разработки отдаём загруженные файлы.
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )
handler404 = "pages.views.page_404"
handler500 = "pages.views.server_error"
