from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from gestion import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.inicio, name='inicio'),
    path('login/', auth_views.LoginView.as_view(redirect_authenticated_user=True), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('panel-control/', views.panel_control, name='panel_control'),
    path('portal-socio/', views.portal_socio, name='portal_socio'),
]