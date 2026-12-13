from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from cases.models import MysteryCase, Clue


SAMPLES = [
    {
        "title": "The Vanishing Blueprint",
        "summary": "A building plan disappeared from a locked design studio. Who had a reason to take it?",
        "story": (
            "At 6:00 PM, architect Mira placed a blue folder containing the original building blueprint "
            "on her desk. At 6:30 PM, the folder was gone. The studio door was locked, and only three "
            "colleagues had been inside that evening. The cleaner says the desk lamp was still warm, "
            "and a small square of blue paper was found beside the window."
        ),
        "category": "Detective",
        "difficulty": "beginner",
        "solution_answer": "The cleaner",
        "solution_explanation": (
            "The cleaner knew the desk lamp was warm and found the blue paper near the window. "
            "In this sample story, the cleaner's statement reveals knowledge of details only the person "
            "who handled the folder would be likely to know. This is a fictional beginner puzzle."
        ),
        "clues": [
            "The studio door showed no sign of being forced.",
            "A blue paper fibre was found near the window.",
            "The cleaner mentioned the warm desk lamp before anyone described the desk."
        ],
    },
    {
        "title": "The Clockmaker's Note",
        "summary": "A mysterious note appeared in a shop that had been closed all day.",
        "story": (
            "A clockmaker opened his shop on Monday and found a folded note beneath the counter. "
            "Three people had keys: the owner, the apprentice, and the delivery manager. "
            "The note mentioned a clock that had not been displayed in the shop window."
        ),
        "category": "Hidden Clues",
        "difficulty": "intermediate",
        "solution_answer": "The apprentice",
        "solution_explanation": (
            "The apprentice had been repairing the hidden clock in the back room and knew it was not "
            "the display clock. The intended answer is the apprentice; the clues are designed for "
            "discussion rather than real-world investigation."
        ),
        "clues": [
            "The owner was out of town.",
            "The delivery manager only entered the front storage area.",
            "The apprentice had access to the back-room repair bench."
        ],
    },
]


class Command(BaseCommand):
    help = "Create a couple of fictional sample mystery cases."

    def handle(self, *args, **options):
        author, _ = User.objects.get_or_create(
            username="mysterybox_demo",
            defaults={"email": "demo@example.com", "is_active": True}
        )
        if not author.has_usable_password():
            author.set_unusable_password()
            author.save()

        for item in SAMPLES:
            case, created = MysteryCase.objects.get_or_create(
                title=item["title"],
                defaults={
                    "summary": item["summary"],
                    "story": item["story"],
                    "category": item["category"],
                    "difficulty": item["difficulty"],
                    "solution_answer": item["solution_answer"],
                    "solution_explanation": item["solution_explanation"],
                    "status": "published",
                    "author": author,
                }
            )
            if created:
                for number, clue in enumerate(item["clues"], start=1):
                    Clue.objects.create(case=case, number=number, text=clue)
                self.stdout.write(self.style.SUCCESS(f"Created: {case.title}"))
            else:
                self.stdout.write(f"Already exists: {case.title}")
