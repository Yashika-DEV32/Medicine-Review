from django.urls import path
from . import views

# path() defines a URL.
# "" means the root URL (http://127.0.0.1:8000/).
# views.home calls the home function we created.
# name="home" gives this URL a reusable name.

urlpatterns = [
    path("", views.home, name="home"),
    path("create/", views.create_review, name="create_review"),
    path("review/<int:review_id>/", views.review_detail, name="review_detail"),
    path("review/<int:review_id>/update/", views.update_review, name="update_review"),
    path("review/<int:review_id>/patch/", views.patch_review, name="patch_review"),
    path("review/<int:review_id>/delete/", views.delete_review, name="delete_review"),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('welcome/',views.welcome,name='welcome')
]
