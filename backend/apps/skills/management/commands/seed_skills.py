"""Idempotent seed for skill categories and a starter skill catalogue."""

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from apps.skills.models import SkillCategory
from apps.skills.services import get_or_create_skill

CATALOGUE = {
    "Programming": ["Python", "JavaScript", "TypeScript", "Java", "C++", "SQL", "React", "Django"],
    "Design": ["UI/UX Design", "Figma", "Graphic Design", "Video Editing", "Photography"],
    "Data & AI": ["Machine Learning", "Data Analysis", "Excel", "Power BI", "Statistics"],
    "Languages": ["English Speaking", "Hindi", "French", "Spanish", "Japanese"],
    "Music & Arts": ["Guitar", "Piano", "Singing", "Drawing", "Painting"],
    "Business": ["Public Speaking", "Marketing", "Resume Writing", "Entrepreneurship"],
    "Academics": ["Calculus", "Physics", "Chemistry", "Technical Writing"],
}


class Command(BaseCommand):
    help = "Seed skill categories and starter skills (safe to run repeatedly)."

    def handle(self, *args, **opts):
        n_cat = n_skill = 0
        for cat_name, skills in CATALOGUE.items():
            cat, created = SkillCategory.objects.get_or_create(
                slug=slugify(cat_name), defaults={"name": cat_name}
            )
            n_cat += created
            for name in skills:
                _, c = get_or_create_skill(name, cat)
                n_skill += c
        self.stdout.write(self.style.SUCCESS(f"Created {n_cat} categories, {n_skill} skills."))
