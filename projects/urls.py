from django.urls import path

from projects import views

app_name = "projects"

urlpatterns = [
    path("", views.root_redirect_view, name="root"),
    path("list", views.projects_list_view, name="list"),
    path("list/", views.projects_list_view),
    path("favorites/", views.favorites_view, name="favorites"),
    path("create-project", views.create_project_view, name="create"),
    path("create-project/", views.create_project_view),
    path("skills/", views.skill_suggestions_view, name="skills_suggest"),
    path("<int:project_id>", views.project_detail_view, name="detail"),
    path("<int:project_id>/", views.project_detail_view),
    path("<int:project_id>/edit", views.edit_project_view, name="edit"),
    path("<int:project_id>/edit/", views.edit_project_view),
    path("<int:project_id>/complete/", views.complete_project_view, name="complete"),
    path(
        "<int:project_id>/toggle-participate/",
        views.toggle_participate_view,
        name="toggle_participate",
    ),
    path(
        "<int:project_id>/toggle-favorite/",
        views.toggle_favorite_view,
        name="toggle_favorite",
    ),
    path(
        "<int:project_id>/skills/add/", views.add_project_skill_view, name="skill_add"
    ),
    path(
        "<int:project_id>/skills/<int:skill_id>/remove/",
        views.remove_project_skill_view,
        name="skill_remove",
    ),
]
