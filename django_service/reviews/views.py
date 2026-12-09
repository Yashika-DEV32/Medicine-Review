
from django.shortcuts import render
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
import jwt
from datetime import datetime, timedelta, timezone
from django.conf import settings
#Home page
@login_required
def home(request):
    return render(request, "reviews/home.html")

#view to create_review page
@login_required
def create_review(request):
    return render(request, "reviews/create_review.html")

#view to review detail after creation
@login_required
def review_detail(request, review_id):
    return render(
        request,
        "reviews/review_detail.html",
        {"review_id": review_id}
    )
#update review
@login_required
def update_review(request, review_id):
    return render(
        request,
        "reviews/update_review.html",
        {"review_id": review_id}
    )

# @login_required
def patch_review(request, review_id):
    return render(
        request,
        "reviews/patch_review.html",
        {"review_id": review_id}
    )

# @login_required
def delete_review(request, review_id):
    return render(request, "reviews/review_detail.html", {"review_id": review_id})


#to register using django auth table
def register(request):

    if request.method == "POST":

        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect("register")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect("register")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect("register")

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, "Registration successful. Please login.")
        return redirect("login")

    return render(request, "reviews/register.html")

#login using django built in authentication

def user_login(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            # Create normal Django session
            login(request, user)

            # Generate JWT token
            payload = {
                "sub": str(user.id),
                "username": user.username,
                "exp": datetime.now(timezone.utc) + timedelta(hours=2)
            }

            token = jwt.encode(
                payload,
                settings.AUTH_TOKEN_SECRET,
                algorithm="HS256"
            )

            # Redirect after successful login
            response = redirect("welcome")

            # Store JWT in HttpOnly cookie
            response.set_cookie(
                key="access_token",
                value=token,
                httponly=True,
                secure=False,  # True when deployed with HTTPS
                samesite="Strict",
                max_age=7200,
                path="/"
            )

            return response

        messages.error(request, "Invalid username or password.")

    return render(request, "reviews/login.html")

#logoit and delete access token
def user_logout(request):

    if request.method == "POST":
        logout(request)

    response = redirect("login")
    response.delete_cookie(
        "access_token",
        path="/",
        samesite="Strict"
    )

    return response
#welcome page after login
@login_required
def welcome(request):
    return render(request, "reviews/welcome.html")