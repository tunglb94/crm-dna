from django.contrib import admin
from django.urls import path, include # <-- Thêm include

admin.site.site_header = "Trang quản trị DNA CRM"
admin.site.site_title = "DNA CRM"
admin.site.index_title = "Chào mừng tới trang quản trị"

urlpatterns = [
    path('jet/', include('jet.urls', 'jet')),  # <-- Thêm dòng này
    path('admin/', admin.site.urls),
    path('admin/quanly/', include('quanly.urls')),
]