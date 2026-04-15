from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    # Link to the planner app URLs
    path('', include('planner.urls')),
    
    # Standard Django auth URLs (login, logout, password change, etc.)
    path('accounts/', include('django.contrib.auth.urls')),
]
