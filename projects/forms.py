from django import forms

from projects.models import Project


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ("name", "description", "github_url", "status")
        labels = {
            "name": "Название проекта",
            "description": "Описание проекта",
            "github_url": "Ссылка на GitHub",
            "status": "Статус",
        }

    def clean_github_url(self):
        github_url = self.cleaned_data.get("github_url", "")
        if github_url and "github.com" not in github_url:
            raise forms.ValidationError("Ссылка должна вести на GitHub")
        return github_url
