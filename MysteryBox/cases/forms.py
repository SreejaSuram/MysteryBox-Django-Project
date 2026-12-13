from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import MysteryCase, CaseComment, Theory


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")


class MysteryCaseForm(forms.ModelForm):
    clues_text = forms.CharField(
        label="Clues (one clue per line)",
        widget=forms.Textarea(attrs={"rows": 5, "placeholder": "A muddy footprint was found near the window.\nThe clock stopped at 8:15."}),
        help_text="Enter at least one clue. Each non-empty line becomes a separate clue."
    )

    class Meta:
        model = MysteryCase
        fields = [
            "title", "summary", "story", "category", "difficulty",
            "solution_answer", "solution_explanation", "status"
        ]
        widgets = {
            "story": forms.Textarea(attrs={"rows": 7}),
            "solution_explanation": forms.Textarea(attrs={"rows": 4}),
            "solution_answer": forms.TextInput(attrs={"placeholder": "Example: The gardener"}),
            "summary": forms.TextInput(attrs={"placeholder": "A short teaser shown on the case card"}),
        }

    def clean_clues_text(self):
        lines = [line.strip() for line in self.cleaned_data["clues_text"].splitlines() if line.strip()]
        if not lines:
            raise forms.ValidationError("Add at least one clue.")
        if len(lines) > 12:
            raise forms.ValidationError("A mystery can have up to 12 clues.")
        return lines


class TheoryForm(forms.ModelForm):
    class Meta:
        model = Theory
        fields = ["answer", "explanation"]
        widgets = {
            "answer": forms.TextInput(attrs={"placeholder": "Who or what do you think is the answer?"}),
            "explanation": forms.Textarea(attrs={"rows": 3, "placeholder": "Explain how the clues support your theory (optional)."}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = CaseComment
        fields = ["body"]
        widgets = {
            "body": forms.Textarea(attrs={"rows": 3, "placeholder": "Share a respectful observation or question..."}),
        }
