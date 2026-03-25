from django.urls import path
from . import views

app_name = "links"

urlpatterns = [
    path("", views.dashboard_home, name="dashboard_home"),
    path("links/", views.link_list, name="link_list"),
    path("links/nuevo/", views.link_create, name="link_create"),
    path("links/<int:pk>/editar/", views.link_update, name="link_update"),
    path("links/<int:pk>/eliminar/", views.link_delete, name="link_delete"),
    path("links/<int:pk>/toggle/", views.link_toggle_status, name="link_toggle_status"),
    path("api/links/", views.api_links, name="api_links"),
]