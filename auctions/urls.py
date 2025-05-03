from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register")
    ,path("creating",views.create,name='creation')
    ,path("listing/<int:listing_id>",views.listing_page,name='listing_page')
    ,path("watchlist",views.watch_list,name="watchlist")
    ,path("category",views.category,name='Category')
    ,path("category/<str:name>",views.category_name,name="category_name")
]
