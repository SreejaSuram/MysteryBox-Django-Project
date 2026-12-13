from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import RegisterForm, MysteryCaseForm, TheoryForm, CommentForm
from .models import MysteryCase, Clue, Theory


def home(request):
    cases = MysteryCase.objects.filter(status="published").select_related("author")
    query = request.GET.get("q", "").strip()
    difficulty = request.GET.get("difficulty", "").strip()
    category = request.GET.get("category", "").strip()

    if query:
        cases = cases.filter(Q(title__icontains=query) | Q(summary__icontains=query) | Q(story__icontains=query))
    if difficulty in {"beginner", "intermediate", "advanced"}:
        cases = cases.filter(difficulty=difficulty)
    if category:
        cases = cases.filter(category__iexact=category)

    categories = (
        MysteryCase.objects.filter(status="published")
        .order_by("category").values_list("category", flat=True).distinct()
    )
    return render(request, "cases/home.html", {
        "cases": cases, "query": query, "difficulty": difficulty,
        "category": category, "categories": categories,
    })


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome to MysteryBox! Your account is ready.")
            return redirect("home")
    else:
        form = RegisterForm()
    return render(request, "registration/register.html", {"form": form})


@login_required
def case_create(request):
    if request.method == "POST":
        form = MysteryCaseForm(request.POST)
        if form.is_valid():
            case = form.save(commit=False)
            case.author = request.user
            case.save()
            for index, clue_text in enumerate(form.cleaned_data["clues_text"], start=1):
                Clue.objects.create(case=case, number=index, text=clue_text)
            messages.success(request, "Your mystery has been created.")
            return redirect(case.get_absolute_url())
    else:
        form = MysteryCaseForm()
    return render(request, "cases/case_form.html", {"form": form})


@login_required
def my_cases(request):
    cases = MysteryCase.objects.filter(author=request.user).order_by("-created_at")
    return render(request, "cases/my_cases.html", {"cases": cases})


def case_detail(request, slug):
    case = get_object_or_404(
        MysteryCase.objects.select_related("author"),
        slug=slug
    )
    if case.status != "published" and case.author_id != request.user.id:
        return redirect("home")

    session_key = f"revealed_clues_{case.pk}"
    revealed_ids = request.session.get(session_key, [])

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "reveal_clue":
            if not request.user.is_authenticated:
                messages.info(request, "Sign in to reveal clues.")
                return redirect("login")
            next_clue = case.clues.exclude(id__in=revealed_ids).first()
            if next_clue:
                revealed_ids.append(next_clue.id)
                request.session[session_key] = revealed_ids
                messages.success(request, f"Clue {next_clue.number} revealed.")
            else:
                messages.info(request, "You have revealed all available clues.")
            return redirect(case.get_absolute_url())

        if action == "submit_theory":
            if not request.user.is_authenticated:
                return redirect("login")
            form = TheoryForm(request.POST)
            if form.is_valid():
                theory, created = Theory.objects.get_or_create(
                    case=case, user=request.user,
                    defaults={
                        "answer": form.cleaned_data["answer"].strip(),
                        "explanation": form.cleaned_data["explanation"],
                    }
                )
                if not created:
                    theory.answer = form.cleaned_data["answer"].strip()
                    theory.explanation = form.cleaned_data["explanation"]
                normalized_guess = " ".join(theory.answer.casefold().split())
                normalized_answer = " ".join(case.solution_answer.casefold().split())
                theory.is_correct = normalized_guess == normalized_answer
                theory.save()
                if theory.is_correct:
                    messages.success(request, "Correct! You solved the mystery. Read the explanation below.")
                else:
                    messages.info(request, "Theory submitted. Not quite right yet — revisit the clues and try again.")
                return redirect(case.get_absolute_url())
        elif action == "add_comment":
            if not request.user.is_authenticated:
                return redirect("login")
            form = CommentForm(request.POST)
            if form.is_valid():
                comment = form.save(commit=False)
                comment.case = case
                comment.user = request.user
                comment.save()
                messages.success(request, "Your comment has been added.")
                return redirect(case.get_absolute_url())

    theory_form = TheoryForm()
    comment_form = CommentForm()
    if request.user.is_authenticated:
        existing_theory = Theory.objects.filter(case=case, user=request.user).first()
        if existing_theory:
            theory_form = TheoryForm(instance=existing_theory)

    theories = case.theories.select_related("user")
    user_solved = theories.filter(user=request.user, is_correct=True).exists() if request.user.is_authenticated else False
    clues = case.clues.all()
    revealed_clues = clues.filter(id__in=revealed_ids)

    return render(request, "cases/case_detail.html", {
        "case": case,
        "clues": clues,
        "revealed_clues": revealed_clues,
        "revealed_count": len(revealed_ids),
        "theory_form": theory_form,
        "comment_form": comment_form,
        "theories": theories,
        "user_solved": user_solved,
    })
