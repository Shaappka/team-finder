from django.conf import settings
from django.db import models


class Project(models.Model):
    STATUS_CHOICES = (
        ("open", "Открыт"),
        ("closed", "Закрыт"),
    )

    name = models.CharField("Название", max_length=200)
    description = models.TextField("Описание", blank=True)
    github_url = models.URLField("GitHub", blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="owned_projects",
        verbose_name="Автор",
    )
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="participating_projects",
        blank=True,
        verbose_name="Участники",
    )
    status = models.CharField(
        "Статус", max_length=10, choices=STATUS_CHOICES, default="open"
    )
    created_at = models.DateTimeField("Дата публикации", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name