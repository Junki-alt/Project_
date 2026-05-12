from django.core.paginator import Paginator

PROJECTS_PER_PAGE = 12
SKILLS_SUGGESTION_LIMIT = 10


def paginate_queryset(request, queryset):
    return Paginator(queryset, PROJECTS_PER_PAGE).get_page(request.GET.get("page"))
