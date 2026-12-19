from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProjectForm
from .models import Project

@login_required
def complete_project(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner == request.user:
        project.status = "closed"
        project.save()
    return JsonResponse({"status": "ok"})


@login_required
def toggle_participate(request, pk):
    project = get_object_or_404(Project, pk=pk)
    participant = False
    if request.user != project.owner and project.status == "open":
        if request.user in project.participants.all():
            project.participants.remove(request.user)
            participant = False
        else:
            project.participants.add(request.user)
            participant = True

    if request.content_type == "application/json":
        return JsonResponse({"status": "ok", "participant": participant})
    return redirect(f"/projects/{project.id}/")

def project_list(request):
    projects_qs = (
        Project.objects.select_related("owner")
        .prefetch_related("participants")
        .order_by("-created_at")
    )
    paginator = Paginator(projects_qs, 12)
    projects = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "projects/project_list.html",
        {"projects": projects, "page_obj": projects},
    )


@login_required
def favorite_projects(request):
    projects_qs = (
        request.user.favorites.select_related("owner")
        .prefetch_related("participants")
        .order_by("-created_at")
    )
    paginator = Paginator(projects_qs, 12)
    projects = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "projects/favorite_projects.html",
        {"projects": projects, "page_obj": projects},
    )


def project_detail(request, pk):
    project = get_object_or_404(
        Project.objects.select_related("owner").prefetch_related("participants"),
        pk=pk,
    )
    return render(request, "projects/project-details.html", {"project": project})


@login_required
def create_or_edit_project(request, pk=None):
    project = get_object_or_404(Project, pk=pk) if pk else None
    if project and project.owner != request.user:
        return redirect(f"/projects/{project.id}/")

    if request.method == "POST":
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            p = form.save(commit=False)
            if not project:
                p.owner = request.user
            p.save()
            if not project:
                p.participants.add(request.user)
            return redirect(f"/projects/{p.id}/")
    else:
        form = ProjectForm(instance=project)

    return render(
        request,
        "projects/create-project.html",
        {"form": form, "is_edit": bool(project)},
    )


@login_required
def finish_project(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner == request.user:
        project.status = "closed"
        project.save()
    return redirect(f"/projects/{project.id}/")


@login_required
def toggle_participate(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.user != project.owner and project.status == "open":
        if request.user in project.participants.all():
            project.participants.remove(request.user)
        else:
            project.participants.add(request.user)
    return redirect(f"/projects/{project.id}/")


@login_required
def toggle_favorite(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.user in project.favorited_by.all():
        request.user.favorites.remove(project)
        is_fav = False
    else:
        request.user.favorites.add(project)
        is_fav = True
    return JsonResponse({"status": "ok", "is_favorite": is_fav})