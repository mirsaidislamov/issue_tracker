from django.contrib.auth import get_user_model
from django.shortcuts import redirect, get_object_or_404, render
from django.urls import reverse_lazy
from django.utils.http import urlencode
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.db.models import Q
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin

from webapp.forms import SearchForm
from webapp.forms.project import ProjectForm
from webapp.models import Project


class ProjectListView(ListView):
    template_name = 'project/project_list.html'
    model = Project
    context_object_name = 'projects'
    paginate_by = 5

    def dispatch(self, request, *args, **kwargs):
        self.search_form = self.get_search_form()
        self.search_value = self.get_search_value()
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.search_value:
            queryset = queryset.filter(Q(name__icontains=self.search_value) | Q(description__icontains=self.search_value))
        return queryset

    def get_context_data(self, object_list = None,**kwargs):
        context = super().get_context_data(object_list=object_list,**kwargs)
        context['search_form'] = self.search_form
        if self.search_value:
            context['query'] = urlencode({'search': self.search_value})
            context['search_value'] = self.search_value
        return context

    def get_search_form(self):
        return SearchForm(self.request.GET)

    def get_search_value(self):
        search_value = ''
        if self.search_form.is_valid():
            search_value = self.search_form.cleaned_data.get('search', '')
        return search_value


class ProjectDetailView(DetailView):
    template_name = 'project/project_detail.html'
    model = Project

    def get_context_data(self, **kwargs):
        context = super(ProjectDetailView, self).get_context_data(**kwargs)
        project = self.object
        context['tasks'] = project.tasks.all()
        context['project_members'] = project.users.all()
        return context


class ProjectCreateView(PermissionRequiredMixin, LoginRequiredMixin, CreateView):
    template_name = 'project/project_create.html'
    form_class = ProjectForm
    permission_required = 'webapp.add_project'

    def form_valid(self, form):
        project = form.save()
        project.users.add(self.request.user)
        return super().form_valid(form)


class ProjectUpdateView(PermissionRequiredMixin, LoginRequiredMixin, UpdateView):
    template_name = 'project/project_update.html'
    form_class = ProjectForm
    model = Project
    permission_required = 'webapp.change_project'

    def get_queryset(self):
        return Project.objects.filter(users=self.request.user)


class ProjectDeleteView(PermissionRequiredMixin, LoginRequiredMixin, DeleteView):
    template_name = 'project/project_delete.html'
    model = Project
    success_url = reverse_lazy('webapp:project_list')
    permission_required = 'webapp.delete_project'

    def get_queryset(self):
        return Project.objects.filter(users=self.request.user)


User = get_user_model()


class ProjectAddUserView(PermissionRequiredMixin, LoginRequiredMixin, View):
    template_name = 'project/project_add_user.html'
    permission_required = 'webapp.change_project'

    def get(self, request, pk):
        project = get_object_or_404(Project, pk=pk)
        available_users = User.objects.exclude(id__in=project.users.values_list('id', flat=True)).order_by('username')
        context = {
            'project': project,
            'available_users': available_users,
        }
        return render(request, self.template_name, context)

    def post(self, request, pk):
        project = get_object_or_404(Project, pk=pk)
        user_id = request.POST.get('user_id')
        if not user_id:
            return redirect('webapp:project_add_user', pk=pk)
        user = get_object_or_404(User, id=user_id)
        if user in project.users.all():
            pass
        else:
            project.users.add(user)

        return redirect('webapp:project_detail', pk=project.pk)

    def get_queryset(self):
        return Project.objects.filter(users=self.request.user)


class ProjectRemoveUserView(PermissionRequiredMixin, LoginRequiredMixin, View):
    template_name = 'project/project_remove_user.html'
    permission_required = 'webapp.change_project'

    def get(self, request, pk):
        project = get_object_or_404(Project, pk=pk)
        members = project.users.all().order_by('username')

        return render(request, self.template_name, {
            'project': project,
            'project_members': members,
        })

    def post(self, request, pk):
        project = get_object_or_404(Project, pk=pk)
        user_id = request.POST.get('user_id')

        if user_id:
            user_to_remove = get_object_or_404(User, id=user_id)
            project.users.remove(user_to_remove)

        return redirect('webapp:project_detail', pk=project.pk)

    def get_queryset(self):
        return Project.objects.filter(users=self.request.user)