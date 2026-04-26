from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

from app.views import extract_notice_preview, index, process_notice_stream

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", index, name="index"),
    path("api/extract-notice/", extract_notice_preview, name="extract_notice_preview"),
    path("api/process-notice/", process_notice_stream, name="process_notice_stream"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
