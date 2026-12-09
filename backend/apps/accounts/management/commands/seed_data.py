"""Idempotent seed command for skill categories, skills, domains, students, and availability."""

from datetime import time
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.accounts.models import AllowedCollegeDomain, User
from apps.profiles.models import StudentProfile
from apps.scheduling.models import AvailabilitySlot
from apps.skills.models import Skill, SkillCategory, StudentSkill


class Command(BaseCommand):
    """Seed sample college domains, skill categories, skills, students, and availability slots."""

    help = (
        "Seed initial SkillSwap data (domains, categories, skills, sample students, availability)."
    )

    @transaction.atomic
    def handle(self, *args, **options):
        domains = [
            ("mit.edu", "Massachusetts Institute of Technology"),
            ("stanford.edu", "Stanford University"),
            ("iitb.ac.in", "IIT Bombay"),
            ("skillswap.edu", "SkillSwap Demo University"),
        ]
        for domain, college_name in domains:
            AllowedCollegeDomain.objects.get_or_create(
                domain=domain,
                defaults={"college_name": college_name, "is_active": True},
            )

        categories_data = [
            (
                "Programming",
                "programming",
                "Software development, algorithms, and backend/frontend frameworks.",
            ),
            ("Design", "design", "UI/UX design, prototyping, visual systems, and graphic design."),
            (
                "Data Science",
                "data-science",
                "Machine learning, data analysis, SQL, and visualization.",
            ),
            (
                "Communication",
                "communication",
                "Public speaking, technical writing, and presentation skills.",
            ),
            (
                "Mathematics",
                "mathematics",
                "Linear algebra, calculus, probability, and discrete math.",
            ),
            (
                "Languages",
                "languages",
                "Spoken and written languages for academic and career growth.",
            ),
        ]
        categories: dict[str, SkillCategory] = {}
        for name, slug, desc in categories_data:
            cat, _ = SkillCategory.objects.get_or_create(
                slug=slug,
                defaults={"name": name, "description": desc, "is_active": True},
            )
            categories[slug] = cat

        skills_data = [
            ("Python", "programming"),
            ("Django", "programming"),
            ("React", "programming"),
            ("PostgreSQL", "data-science"),
            ("Machine Learning", "data-science"),
            ("UI-UX", "design"),
            ("Figma", "design"),
            ("Public Speaking", "communication"),
            ("Linear Algebra", "mathematics"),
            ("Spanish", "languages"),
        ]
        skills: dict[str, Skill] = {}
        for skill_name, cat_slug in skills_data:
            skill, _ = Skill.objects.get_or_create(
                normalized_name=skill_name.lower(),
                defaults={"name": skill_name, "category": categories[cat_slug]},
            )
            skills[skill_name.lower()] = skill

        sample_students = [
            {
                "email": "alex.rivera@mit.edu",
                "full_name": "Alex Rivera",
                "college_name": "MIT",
                "department": "Computer Science",
                "graduation_year": 2027,
                "college_preference": StudentProfile.CollegePreference.SAME_COLLEGE,
                "timezone": "UTC",
                "avg_rating": Decimal("4.80"),
                "review_count": 5,
                "offered": [("UI-UX", 4, "2 years designing mobile and web prototypes")],
                "wanted": [("Python", 3, "Build backend APIs and data scripts")],
                "slots": [(1, time(16, 0), time(18, 0)), (3, time(16, 0), time(17, 20))],
            },
            {
                "email": "maya.lin@mit.edu",
                "full_name": "Maya Lin",
                "college_name": "MIT",
                "department": "Computer Science",
                "graduation_year": 2026,
                "college_preference": StudentProfile.CollegePreference.SAME_COLLEGE,
                "timezone": "UTC",
                "avg_rating": Decimal("4.50"),
                "review_count": 4,
                "offered": [("Python", 5, "Teaching assistant for Intro to CS & Django")],
                "wanted": [("UI-UX", 3, "Improve portfolio design systems")],
                "slots": [(1, time(16, 0), time(18, 0)), (3, time(17, 0), time(19, 0))],
            },
            {
                "email": "sam.patel@mit.edu",
                "full_name": "Sam Patel",
                "college_name": "MIT",
                "department": "Electrical Engineering",
                "graduation_year": 2027,
                "college_preference": StudentProfile.CollegePreference.ANY,
                "timezone": "UTC",
                "avg_rating": Decimal("4.70"),
                "review_count": 3,
                "offered": [
                    ("Django", 4, "Built 3 production REST backends"),
                    ("PostgreSQL", 4, "Query tuning"),
                ],
                "wanted": [("React", 3, "Frontend state management")],
                "slots": [(2, time(14, 0), time(16, 0)), (5, time(10, 0), time(12, 0))],
            },
            {
                "email": "liam.chen@stanford.edu",
                "full_name": "Liam Chen",
                "college_name": "Stanford University",
                "department": "Product Design",
                "graduation_year": 2026,
                "college_preference": StudentProfile.CollegePreference.ANY,
                "timezone": "America/Los_Angeles",
                "avg_rating": Decimal("4.90"),
                "review_count": 7,
                "offered": [
                    ("Figma", 5, "Design systems lead"),
                    ("UI-UX", 5, "User research & wireframing"),
                ],
                "wanted": [("React", 2, "Interactive component prototyping")],
                "slots": [(0, time(18, 0), time(20, 0)), (4, time(18, 0), time(20, 0))],
            },
            {
                "email": "ananya.sharma@iitb.ac.in",
                "full_name": "Ananya Sharma",
                "college_name": "IIT Bombay",
                "department": "Data Science",
                "graduation_year": 2027,
                "college_preference": StudentProfile.CollegePreference.ANY,
                "timezone": "Asia/Kolkata",
                "avg_rating": Decimal("4.60"),
                "review_count": 2,
                "offered": [
                    ("Machine Learning", 4, "Kaggle notebooks & PyTorch"),
                    ("Linear Algebra", 5, "Peer tutor"),
                ],
                "wanted": [("Public Speaking", 3, "Conference talk prep")],
                "slots": [(2, time(12, 0), time(14, 0)), (6, time(9, 0), time(11, 0))],
            },
            {
                "email": "noah.kim@mit.edu",
                "full_name": "Noah Kim",
                "college_name": "MIT",
                "department": "Mathematics",
                "graduation_year": 2028,
                "college_preference": StudentProfile.CollegePreference.ANY,
                "timezone": "UTC",
                "avg_rating": Decimal("0.00"),
                "review_count": 0,
                "offered": [
                    ("Python", 4, "Scientific computing in NumPy"),
                    ("Linear Algebra", 4, "Math lab mentor"),
                ],
                "wanted": [("Spanish", 2, "Conversational practice")],
                "slots": [(1, time(16, 0), time(17, 30)), (5, time(15, 0), time(17, 0))],
            },
        ]

        for entry in sample_students:
            user, created = User.objects.get_or_create(
                email=entry["email"],
                defaults={
                    "role": User.Role.STUDENT,
                    "is_verified": True,
                    "is_active": True,
                },
            )
            if created:
                user.set_password("SeedPass123!")
                user.save(update_fields=["password"])

            StudentProfile.objects.get_or_create(
                user=user,
                defaults={
                    "full_name": entry["full_name"],
                    "college_name": entry["college_name"],
                    "department": entry["department"],
                    "graduation_year": entry["graduation_year"],
                    "college_preference": entry["college_preference"],
                    "timezone": entry["timezone"],
                    "avg_rating": entry["avg_rating"],
                    "review_count": entry["review_count"],
                    "onboarding_completed": True,
                },
            )

            for skill_name, level, exp in entry["offered"]:
                StudentSkill.objects.get_or_create(
                    student=user,
                    skill=skills[skill_name.lower()],
                    skill_type=StudentSkill.SkillType.OFFERED,
                    defaults={"proficiency_level": level, "teaching_experience": exp},
                )

            for skill_name, level, obj in entry["wanted"]:
                StudentSkill.objects.get_or_create(
                    student=user,
                    skill=skills[skill_name.lower()],
                    skill_type=StudentSkill.SkillType.WANTED,
                    defaults={"proficiency_level": level, "learning_objective": obj},
                )

            for day, start_t, end_t in entry["slots"]:
                AvailabilitySlot.objects.get_or_create(
                    student=user,
                    day_of_week=day,
                    start_time_utc=start_t,
                    end_time_utc=end_t,
                    defaults={"is_active": True},
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {len(domains)} domains, {len(categories)} categories, "
                f"{len(skills)} skills, and {len(sample_students)} students."
            )
        )
