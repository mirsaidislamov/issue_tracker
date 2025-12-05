from django.contrib.auth import get_user_model
from django.db import models
from django.urls import reverse

User = get_user_model()


class Project(models.Model):
    start_date = models.DateField(verbose_name='Дата начала')
    end_date = models.DateField(blank=True, null=True, verbose_name='Дата окончания')
    name = models.CharField(max_length=100, verbose_name='Название проекта')
    description = models.TextField(blank=True, null=True, verbose_name='Описание')
    users = models.ManyToManyField(User, related_name='projects', blank=True, verbose_name='Пользователи')

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('webapp:project_detail', kwargs={'pk': self.pk})