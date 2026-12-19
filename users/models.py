from django.contrib.auth.models import AbstractUser
from django.db import models
from .managers import UserManager

class User(AbstractUser):
    username = None
    email = models.EmailField("Email", unique=True)

    name = models.CharField("Имя", max_length=150)
    surname = models.CharField("Фамилия", max_length=150)
    avatar = models.ImageField("Аватар", upload_to="avatars/", blank=True, null=True)
    about = models.TextField("Описание", blank=True)
    phone = models.CharField("Телефон", max_length=20, blank=True)
    github_url = models.URLField("GitHub", blank=True)

    favorites = models.ManyToManyField(
        "projects.Project",
        related_name="favorited_by",
        blank=True,
        verbose_name="Избранные проекты",
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name", "surname"]

    objects = UserManager()

    def __str__(self):
        return f"{self.name} {self.surname} ({self.email})"