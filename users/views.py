import json
from http import HTTPStatus

from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.http import HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from users.forms import LoginForm, ProfileEditForm, RegisterForm, UserPasswordChangeForm
from users.models import Skill, User

PARTICIPANTS_PER_PAGE = 12
SKILLS_SUGGESTION_LIMIT = 10
FILTER_OWNERS_OF_FAVORITE_PROJECTS = "owners-of-favorite-projects"
FILTER_OWNERS_OF_PARTICIPATING_PROJECTS = "owners-of-participating-projects"
FILTER_INTERESTED_IN_MY_PROJECTS = "interested-in-my-projects"
FILTER_PARTICIPANTS_OF_MY_PROJECTS = "participants-of-my-projects"


def paginate_queryset(request, queryset):
    return Paginator(queryset, PARTICIPANTS_PER_PAGE).get_page(request.GET.get("page"))


class RegisterView(View):
    template_name = "users/register.html"

    def get(self, request):
        return render(request, self.template_name, {"form": RegisterForm()})

    def post(self, request):
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("projects:list")
        return render(request, self.template_name, {"form": form})


class LoginView(View):
    template_name = "users/login.html"

    def get(self, request):
        return render(request, self.template_name, {"form": LoginForm()})

    def post(self, request):
        form = LoginForm(request.POST, request=request)
        if form.is_valid():
            login(request, form.user)
            return redirect("projects:list")
        return render(request, self.template_name, {"form": form})


def logout_view(request):
    logout(request)
    return redirect("projects:list")


def participants_list_view(request):
    participants_qs = User.objects.all()
    active_filter = ""

    if request.user.is_authenticated:
        active_filter = request.GET.get("filter", "")
        if active_filter == FILTER_OWNERS_OF_FAVORITE_PROJECTS:
            project_ids = request.user.favorites.values_list("id", flat=True)
            participants_qs = participants_qs.filter(owned_projects__in=project_ids)
        elif active_filter == FILTER_OWNERS_OF_PARTICIPATING_PROJECTS:
            project_ids = request.user.participated_projects.values_list(
                "id", flat=True
            )
            participants_qs = participants_qs.filter(owned_projects__in=project_ids)
        elif active_filter == FILTER_INTERESTED_IN_MY_PROJECTS:
            my_project_ids = request.user.owned_projects.values_list("id", flat=True)
            participants_qs = participants_qs.filter(favorites__in=my_project_ids)
        elif active_filter == FILTER_PARTICIPANTS_OF_MY_PROJECTS:
            my_project_ids = request.user.owned_projects.values_list("id", flat=True)
            participants_qs = participants_qs.filter(
                participated_projects__in=my_project_ids
            )

    active_skill = request.GET.get("skill", "")
    if active_skill:
        participants_qs = participants_qs.filter(skills__name=active_skill)

    participants_qs = participants_qs.distinct().order_by("-id")
    page_obj = paginate_queryset(request, participants_qs)
    all_skills = Skill.objects.all()
    return render(
        request,
        "users/participants.html",
        {
            "participants": page_obj.object_list,
            "page_obj": page_obj,
            "all_skills": all_skills,
            "active_skill": active_skill,
            "active_filter": active_filter,
        },
    )


def user_detail_view(request, user_id):
    participant = get_object_or_404(
        User.objects.prefetch_related("owned_projects"), pk=user_id
    )
    return render(request, "users/user-details.html", {"user": participant})


@login_required
def edit_profile_view(request):
    if request.method == "POST":
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect("users:detail", user_id=request.user.id)
    else:
        form = ProfileEditForm(instance=request.user)
    return render(
        request, "users/edit_profile.html", {"form": form, "user": request.user}
    )


class ChangePasswordView(LoginRequiredMixin, View):
    template_name = "users/change_password.html"

    def get(self, request):
        form = UserPasswordChangeForm(user=request.user)
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = UserPasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            form.save()
            return redirect("users:detail", user_id=request.user.id)
        return render(request, self.template_name, {"form": form})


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
def add_user_skill_view(request, user_id):
    if request.method != "POST":
        return HttpResponseBadRequest("POST only")
    user = get_object_or_404(User, pk=user_id)
    if user != request.user:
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
    added = not user.skills.filter(id=skill.id).exists()
    if added:
        user.skills.add(skill)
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
def remove_user_skill_view(request, user_id, skill_id):
    if request.method != "POST":
        return HttpResponseBadRequest("POST only")
    user = get_object_or_404(User, pk=user_id)
    if user != request.user:
        return JsonResponse({"status": "forbidden"}, status=HTTPStatus.FORBIDDEN)
    skill = get_object_or_404(Skill, pk=skill_id)
    if user.skills.filter(id=skill.id).exists():
        user.skills.remove(skill)
    return JsonResponse({"status": "ok"})
