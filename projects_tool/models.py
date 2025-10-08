from django.db import models
from django.core.validators import (
    MinValueValidator,
    MaxValueValidator,
    RegexValidator,
)
from django.utils.text import slugify


# -----------------------------
#  PROJECT MODEL
# -----------------------------
class Project(models.Model):
    title = models.CharField(
        max_length=64,
        unique=True,
        null=False,
        blank=False,
    )
    description = models.CharField(
        max_length=256,
        blank=True,
    )
    image = models.ImageField(
        upload_to="media/",
        blank=True,
        null=True,
    )
    slug = models.SlugField(
        unique=True,
        blank=True,
    )

    def save(self, *args, **kwargs):
        # Automatically create slug from title if not set
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Project"
        verbose_name_plural = "Projects"


# -----------------------------
#  BOARD MODEL
# -----------------------------
class Board(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="boards",
    )
    title = models.CharField(
        max_length=64,
        null=False,
        blank=False,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["project", "title"],
                name="unique_board_title_within_project",
            )
        ]

    def __str__(self):
        return f"{self.title} ({self.project.title})"


# -----------------------------
#  LIST MODEL
# -----------------------------
class List(models.Model):
    board = models.ForeignKey(
        Board,
        on_delete=models.CASCADE,
        related_name="lists",
    )
    title = models.CharField(
        max_length=64,
        null=False,
        blank=False,
    )
    position = models.PositiveIntegerField(
        validators=[MinValueValidator(0)]
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["board", "title"],
                name="unique_list_title_within_board",
            )
        ]

    def __str__(self):
        return f"{self.title} (Board: {self.board.title})"


# -----------------------------
#  LABEL MODEL
# -----------------------------
HEX_COLOUR_VALIDATOR = RegexValidator(
    regex=r"^#[A-Fa-f0-9]{6}$",
    message="Colour must be a valid 6-digit hex code (e.g. #A1B2C3).",
)


class Label(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="labels",
    )
    title = models.CharField(
        max_length=32,
        null=False,
        blank=False,
    )
    colour = models.CharField(
        max_length=7,
        validators=[HEX_COLOUR_VALIDATOR],
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["project", "title"],
                name="unique_label_within_project",
            )
        ]

    def __str__(self):
        return f"{self.title} ({self.colour})"


# -----------------------------
#  TASK MODEL
# -----------------------------
class Task(models.Model):
    PRIORITY_CHOICES = [
        ("HIGH", "High"),
        ("MEDIUM", "Medium"),
        ("LOW", "Low"),
    ]

    # Primary key explicitly defined for clarity
    task_no = models.AutoField(primary_key=True)
    list = models.ForeignKey(
        List,
        on_delete=models.CASCADE,
        related_name="tasks",
    )
    title = models.CharField(
        max_length=64,
        null=False,
        blank=False,
    )
    description = models.CharField(
        max_length=512,
        blank=True,
        null=True,
    )
    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default="MEDIUM",
    )
    story_points = models.PositiveIntegerField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100),
        ]
    )
    labels = models.ManyToManyField(
        Label,
        blank=True,
        related_name="tasks",
    )

    class Meta:
        verbose_name = "Task"
        verbose_name_plural = "Tasks"

    def clean(self):
        """Custom validator for story_points divisibility by 5."""
        if self.story_points % 5 != 0:
            from django.core.exceptions import ValidationError
            raise ValidationError(
                {"story_points": "Story points must be divisible by 5."}
            )

    def __str__(self):
        return f"{self.title} ({self.priority})"
