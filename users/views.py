from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from .forms import (
    CustomPasswordChangeForm,
    LoginForm,
    ProfileEditForm,
    RegisterForm,
)
from .models import User


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("users:login")
    else:
        form = RegisterForm()
    return render(request, "users/register.html", {"form": form})


def login_view(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data["email"],
                password=form.cleaned_data["password"],
            )
            if user:
                login(request, user)
                return redirect(request.GET.get("next") or "/projects/list")
            form.add_error(None, "Invalid email or password")
    else:
        form = LoginForm()
    return render(request, "users/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("/projects/list")


def user_detail(request, pk):
    profile_user = get_object_or_404(User, pk=pk)
    return render(request, "users/user-details.html", {"user": profile_user})


@login_required
def edit_profile(request):
    if request.method == "POST":
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect(f"/users/{request.user.id}/")
    else:
        form = ProfileEditForm(instance=request.user)
    return render(request, "users/edit_profile.html", {"form": form})


@login_required
def change_password(request):
    if request.method == "POST":
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            return redirect(f"/users/{request.user.id}/")
    else:
        form = CustomPasswordChangeForm(request.user)
    return render(request, "users/change_password.html", {"form": form})


def participants_list(request):
    users_qs = User.objects.all().order_by("-date_joined")
    active_filter = request.GET.get("filter")

    if request.user.is_authenticated and active_filter:
        if active_filter == "owners-of-favorite-projects":
            users_qs = users_qs.filter(
                owned_projects__in=request.user.favorites.all()
            ).distinct()
        elif active_filter == "owners-of-participating-projects":
            users_qs = (
                users_qs.filter(owned_projects__participants=request.user)
                .exclude(pk=request.user.pk)
                .distinct()
            )
        elif active_filter == "interested-in-my-projects":
            users_qs = users_qs.filter(favorites__owner=request.user).distinct()
        elif active_filter == "participants-of-my-projects":
            users_qs = (
                users_qs.filter(participating_projects__owner=request.user)
                .exclude(pk=request.user.pk)
                .distinct()
            )

    paginator = Paginator(users_qs, 12)
    participants = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "users/participants.html",
        {
            "participants": participants,
            "active_filter": active_filter,
            "page_obj": participants,
        },
    )