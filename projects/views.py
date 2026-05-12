import json
from http import HTTPStatus

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from projects.forms import ProjectForm
from projects.models import Project
from projects.utils import SKILLS_SUGGESTION_LIMIT, paginate_queryset
from users.models import Skill


def projects_list_view(request):
    projects_qs = Project.objects.select_related("owner").prefetch_related(
        "participants"
    )
    active_skill = request.GET.get("skill", "")
    if active_skill:
        projects_qs = projects_qs.filter(skills__name=active_skill)
    projects_qs = projects_qs.distinct().order_by("-created_at")
    page_obj = paginate_queryset(request, projects_qs)
    return render(
        request,
        "projects/project_list.html",
        {
            "projects": page_obj.object_list,
            "page_obj": page_obj,
            "all_skills": Skill.objects.all(),
            "active_skill": active_skill,
        },
    )


def project_detail_view(request, project_id):
    project = get_object_or_404(
        Project.objects.select_related("owner").prefetch_related(
            "participants", "skills"
        ),
        pk=project_id,
    )
    return render(request, "projects/project-details.html", {"project": project})


@login_required
def create_project_view(request):
    if request.method == "POST":
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            project.participants.add(request.user)
            return redirect("projects:detail", project_id=project.id)
    else:
        form = ProjectForm()
    return render(
        request, "projects/create-project.html", {"form": form, "is_edit": False}
    )


@login_required
def edit_project_view(request, project_id):
    project = get_object_or_404(Project, pk=project_id, owner=request.user)
    if request.method == "POST":
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            return redirect("projects:detail", project_id=project.id)
    else:
        form = ProjectForm(instance=project)
    return render(
        request, "projects/create-project.html", {"form": form, "is_edit": True}
    )


@login_required
def complete_project_view(request, project_id):
    if request.method != "POST":
        return HttpResponseBadRequest("POST only")
    project = get_object_or_404(Project, pk=project_id)
    if project.owner_id != request.user.id or project.status != Project.STATUS_OPEN:
        return JsonResponse({"status": "forbidden"}, status=HTTPStatus.FORBIDDEN)
    project.status = Project.STATUS_CLOSED
    project.save(update_fields=["status"])
    return JsonResponse({"status": "ok", "project_status": Project.STATUS_CLOSED})


@login_required
def toggle_participate_view(request, project_id):
    if request.method != "POST":
        return HttpResponseBadRequest("POST only")
    project = get_object_or_404(Project, pk=project_id)
    is_participant = project.participants.filter(id=request.user.id).exists()
    if is_participant:
        project.participants.remove(request.user)
    else:
        project.participants.add(request.user)
    return JsonResponse({"status": "ok", "participant": not is_participant})


@login_required
def toggle_favorite_view(request, project_id):
    if request.method != "POST":
        return HttpResponseBadRequest("POST only")
    project = get_object_or_404(Project, pk=project_id)
    is_favorited = request.user.favorites.filter(id=project.id).exists()
    if is_favorited:
        request.user.favorites.remove(project)
    else:
        request.user.favorites.add(project)
    return JsonResponse({"status": "ok", "favorited": not is_favorited})


@login_required
def favorites_view(request):
    favorites_qs = request.user.favorites.select_related("owner").prefetch_related(
        "participants"
    )
    page_obj = paginate_queryset(request, favorites_qs)
    return render(
        request,
        "projects/favorite_projects.html",
        {"projects": page_obj.object_list, "page_obj": page_obj},
    )


@login_required
def skill_suggestions_view(request):
    query = request.GET.get("q", "").strip()
    qs = (
        Skill.objects.filter(name__istartswith=query).order_by("name")[
            :SKILLS_SUGGESTION_LIMIT
        ]
        if query
        else Skill.objects.none()
    )
    return JsonResponse(list(qs.values("id", "name")), safe=False)


@login_required
def add_project_skill_view(request, project_id):
    if request.method != "POST":
        return HttpResponseBadRequest("POST only")
    project = get_object_or_404(Project, pk=project_id)
    if project.owner_id != request.user.id:
        return JsonResponse({"status": "forbidden"}, status=HTTPStatus.FORBIDDEN)

    payload = json.loads(request.body or "{}")
    skill_id = payload.get("skill_id")
    name = (payload.get("name") or "").strip()
    created = False
    if skill_id:
        skill = get_object_or_404(Skill, pk=skill_id)
    elif name:
        skill, created = Skill.objects.get_or_create(name=name)
    else:
        return JsonResponse(
            {"status": "error", "message": "skill_id or name required"},
            status=HTTPStatus.BAD_REQUEST,
        )

    added = not project.skills.filter(id=skill.id).exists()
    if added:
        project.skills.add(skill)
    return JsonResponse(
        {
            "id": skill.id,
            "name": skill.name,
            "skill_id": skill.id,
            "created": created,
            "added": added,
        }
    )


@login_required
def remove_project_skill_view(request, project_id, skill_id):
    if request.method != "POST":
        return HttpResponseBadRequest("POST only")
    project = get_object_or_404(Project, pk=project_id)
    if project.owner_id != request.user.id:
        return JsonResponse({"status": "forbidden"}, status=HTTPStatus.FORBIDDEN)
    skill = get_object_or_404(Skill, pk=skill_id)
    project.skills.remove(skill)
    return JsonResponse({"status": "ok"})


def root_redirect_view(request):
    return redirect("projects:list")
