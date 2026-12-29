from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from tracker import views

admin.site.login_template = "tracker/login.html"
admin.site.site_header = "Portfolio Tracker - mrcaption49"
admin.site.site_title = "Portfolio admin"
admin.site.index_title = "Deposits and accounts"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", LoginView.as_view(template_name="tracker/login.html"), name="login"),
    path("signup/", views.signup, name="signup"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("", views.home),
    path("api/items/", views.items),
    path("api/items/<str:uid>/", views.item),
]
