
from django.urls import path
from . import views

urlpatterns = [
    path('',               views.login_view,      name='login'),
    path('register/',      views.register_view,   name='register'),
    path('logout/',        views.logout_view,      name='logout'),
    path('dashboard/',     views.dashboard_view,   name='dashboard'),
    path('report/submit/', views.submit_report,    name='submit_report'),
    path('admin-panel/',   views.admin_dashboard,  name='admin_dashboard'),
    path('report/update/<int:report_id>/', views.update_report, name='update_report'),
]