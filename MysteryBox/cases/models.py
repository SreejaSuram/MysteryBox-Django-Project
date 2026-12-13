from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class MysteryCase(models.Model):
    DIFFICULTY_CHOICES = [
        ("beginner", "Beginner"),
        ("intermediate", "Intermediate"),
        ("advanced", "Advanced"),
    ]
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("published", "Published"),
    ]

    title = models.CharField(max_length=140)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    summary = models.CharField(max_length=240)
    story = models.TextField()
    category = models.CharField(max_length=60, default="General")
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default="beginner")
    solution_answer = models.CharField(max_length=160, help_text="The answer players should discover. Keep it concise.")
    solution_explanation = models.TextField(help_text="Shown after a player submits the correct answer.")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="published")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="mystery_cases")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:140] or "mystery"
            candidate = base
            counter = 2
            while MysteryCase.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base}-{counter}"
                counter += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("case_detail", kwargs={"slug": self.slug})

    def __str__(self):
        return self.title


class Clue(models.Model):
    case = models.ForeignKey(MysteryCase, on_delete=models.CASCADE, related_name="clues")
    number = models.PositiveIntegerField()
    text = models.TextField()

    class Meta:
        ordering = ["number"]
        constraints = [
            models.UniqueConstraint(fields=["case", "number"], name="unique_clue_number_per_case")
        ]

    def __str__(self):
        return f"{self.case.title} — Clue {self.number}"


class Theory(models.Model):
    case = models.ForeignKey(MysteryCase, on_delete=models.CASCADE, related_name="theories")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="theories")
    answer = models.CharField(max_length=160)
    explanation = models.TextField(max_length=1200, blank=True)
    is_correct = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["case", "user"], name="one_theory_per_user_per_case")
        ]

    def __str__(self):
        return f"{self.user} — {self.case}"


class CaseComment(models.Model):
    case = models.ForeignKey(MysteryCase, on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="case_comments")
    body = models.TextField(max_length=800)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Comment by {self.user} on {self.case}"
