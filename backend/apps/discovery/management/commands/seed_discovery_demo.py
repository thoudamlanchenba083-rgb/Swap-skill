"""Demo data for discovery testing/performance checks. NOT the Track 1 seed command."""

import random

from django.contrib.auth.hashers import make_password
from django.core.management import call_command
from django.core.management.base import BaseCommand

from apps.accounts.models import User
from apps.profiles.models import StudentProfile
from apps.skills.models import Skill, StudentSkill

COLLEGES = ["NIT Manipur", "IIT Madras", "Anna University", "Delhi University", "VIT Chennai"]
FIRST = ["Priya", "Arjun", "Nigita", "Rahul", "Ananya", "Kiran", "Meera", "Sanjay", "Lina", "Dev"]
LAST = ["Singh", "Thoudam", "Sharma", "Iyer", "Devi", "Nair", "Rao", "Khan", "Das", "Roy"]


class Command(BaseCommand):
    help = "Create N verified demo students with random offered/wanted skills."

    def add_arguments(self, parser):
        parser.add_argument("--students", type=int, default=1000)
        parser.add_argument("--seed", type=int, default=42)

    def handle(self, *args, **opts):
        random.seed(opts["seed"])
        call_command("seed_skills", verbosity=0)
        skills = list(Skill.objects.all())
        pw = make_password("demo-pass-123")  # hash once; 1000 hashes would take minutes
        start = User.objects.filter(email__startswith="demo").count()
        users = [
            User(email=f"demo{start + i}@college.edu", password=pw, is_verified=True)
            for i in range(opts["students"])
        ]
        User.objects.bulk_create(users)
        StudentProfile.objects.bulk_create(
            StudentProfile(
                user=u,
                full_name=f"{random.choice(FIRST)} {random.choice(LAST)}",
                college_name=random.choice(COLLEGES),
                avg_rating=round(random.uniform(2.5, 5), 2),
                review_count=random.randint(0, 40),
                onboarding_completed=True,
            )
            for u in users
        )
        rows = []
        for u in users:
            picks = random.sample(skills, 6)
            for s in picks[:3]:
                rows.append(
                    StudentSkill(
                        student=u,
                        skill=s,
                        skill_type="offered",
                        proficiency_level=random.randint(1, 5),
                    )
                )
            for s in picks[3:]:
                rows.append(
                    StudentSkill(
                        student=u,
                        skill=s,
                        skill_type="wanted",
                        proficiency_level=random.randint(1, 5),
                    )
                )
        StudentSkill.objects.bulk_create(rows)
        self.stdout.write(self.style.SUCCESS(f"Created {len(users)} demo students."))
