from django.urls import path

from users import views

app_name = "users"

urlpatterns = [
    path("register/", views.RegisterView.as_view(), name="register"),
    path("login/", views.LoginView.as_view(), name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("list", views.participants_list_view, name="list"),
    path("list/", views.participants_list_view),
    path("edit-profile", views.edit_profile_view, name="edit_profile"),
    path("edit-profile/", views.edit_profile_view),
    path("change-password", views.ChangePasswordView.as_view(), name="change_password"),
    path("change-password/", views.ChangePasswordView.as_view()),
    path("skills/", views.skill_suggestions_view, name="skills_suggest"),
    path("<int:user_id>/skills/add/", views.add_user_skill_view, name="skill_add"),
    path(
        "<int:user_id>/skills/<int:skill_id>/remove/",
        views.remove_user_skill_view,
        name="skill_remove",
    ),
    path("<int:user_id>", views.user_detail_view, name="detail"),
    path("<int:user_id>/", views.user_detail_view),
]
