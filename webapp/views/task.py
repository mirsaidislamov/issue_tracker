from django.shortcuts import get_object_or_404, redirect
from django.views.generic import CreateView, UpdateView, DeleteView, DetailView
from django.urls import reverse
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin

from webapp.forms import TaskForm
from webapp.models import Task, Project


class TaskDetailView(DetailView):
    template_name = 'task/task_detail.html'
    model = Task


class TaskCreateView(PermissionRequiredMixin, LoginRequiredMixin, CreateView):
    model = Task
    template_name = 'task/task_add.html'
    form_class = TaskForm
    permission_required = 'webapp.add_task'

    def dispatch(self, request, *args, **kwargs):
        self.project = get_object_or_404(Project, pk=self.kwargs['pk'], users=request.user)
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return reverse('webapp:project_detail', kwargs={'pk': self.object.project.pk})

    def form_valid(self, form):
        task = form.save(commit=False)
        task.project = self.project
        task.save()
        task.users.add(self.request.user)
        form.save_m2m()
        return redirect('webapp:project_detail', pk=self.project.pk)


class TaskUpdateView(PermissionRequiredMixin, LoginRequiredMixin, UpdateView):
    template_name = 'task/task_update.html'
    form_class = TaskForm
    model = Task
    permission_required = 'webapp.change_task'

    def get_success_url(self):
        return reverse('webapp:project_detail', kwargs={'pk': self.object.project.pk})

    def get_queryset(self):
        return Task.objects.filter(project__users=self.request.user)


class TaskDeleteView(PermissionRequiredMixin, LoginRequiredMixin, DeleteView):
    template_name = 'task/task_delete.html'
    model = Task
    permission_required = 'webapp.delete_task'

    def get_success_url(self):
        return reverse('webapp:project_detail', kwargs={'pk': self.object.project.pk})

    def get_queryset(self):
        return Task.objects.filter(project__users=self.request.user)