from django.contrib import admin
from .models import MysteryCase, Clue, Theory, CaseComment


class ClueInline(admin.TabularInline):
    model = Clue
    extra = 0


@admin.register(MysteryCase)
class MysteryCaseAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "difficulty", "status", "created_at")
    list_filter = ("difficulty", "status", "category")
    search_fields = ("title", "summary", "story")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ClueInline]


@admin.register(Theory)
class TheoryAdmin(admin.ModelAdmin):
    list_display = ("case", "user", "answer", "is_correct", "created_at")
    list_filter = ("is_correct",)
    search_fields = ("case__title", "user__username", "answer")


@admin.register(CaseComment)
class CaseCommentAdmin(admin.ModelAdmin):
    list_display = ("case", "user", "created_at")
    search_fields = ("case__title", "user__username", "body")
