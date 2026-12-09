"""Database constraint tests verifying Phase 2 schema integrity rules."""

from datetime import time, timedelta

import pytest
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.accounts.models import User
from apps.exchanges.models import ExchangeRequest
from apps.moderation.models import UserBlock
from apps.reviews.models import Review
from apps.scheduling.models import AvailabilitySlot, Session
from apps.skills.models import Skill, SkillCategory, StudentSkill


@pytest.mark.django_db
def test_student_skill_unique_constraint_and_case_normalization():
    user = User.objects.create_user(email="u1@mit.edu", password="Pass1234!", is_verified=True)
    cat = SkillCategory.objects.create(name="Programming", slug="programming")
    s1 = Skill.objects.create(category=cat, name="Python")
    assert s1.normalized_name == "python"

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Skill.objects.create(category=cat, name="  python  ")

    StudentSkill.objects.create(
        student=user,
        skill=s1,
        skill_type=StudentSkill.SkillType.OFFERED,
        proficiency_level=4,
    )
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            StudentSkill.objects.create(
                student=user,
                skill=s1,
                skill_type=StudentSkill.SkillType.OFFERED,
                proficiency_level=5,
            )


@pytest.mark.django_db
def test_exchange_request_no_self_request_and_no_duplicate_pending():
    u1 = User.objects.create_user(email="a@mit.edu", password="Pass1234!", is_verified=True)
    u2 = User.objects.create_user(email="b@mit.edu", password="Pass1234!", is_verified=True)

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            ExchangeRequest.objects.create(sender=u1, receiver=u1)

    ExchangeRequest.objects.create(sender=u1, receiver=u2, status=ExchangeRequest.Status.PENDING)
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            ExchangeRequest.objects.create(
                sender=u1, receiver=u2, status=ExchangeRequest.Status.PENDING
            )


@pytest.mark.django_db
def test_review_unique_per_session_reviewer_and_no_self_review():
    u1 = User.objects.create_user(email="r1@mit.edu", password="Pass1234!", is_verified=True)
    u2 = User.objects.create_user(email="r2@mit.edu", password="Pass1234!", is_verified=True)
    req = ExchangeRequest.objects.create(
        sender=u1, receiver=u2, status=ExchangeRequest.Status.ACCEPTED
    )
    start = timezone.now()
    session = Session.objects.create(
        exchange_request=req,
        proposer=u1,
        start_time_utc=start,
        duration_minutes=60,
        end_time_utc=start + timedelta(minutes=60),
        status=Session.Status.COMPLETED,
    )

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Review.objects.create(session=session, reviewer=u1, reviewee=u1, rating=5)

    Review.objects.create(session=session, reviewer=u1, reviewee=u2, rating=5)
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Review.objects.create(session=session, reviewer=u1, reviewee=u2, rating=4)


@pytest.mark.django_db
def test_availability_and_block_check_constraints():
    u1 = User.objects.create_user(email="s1@mit.edu", password="Pass1234!", is_verified=True)

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            AvailabilitySlot.objects.create(
                student=u1,
                day_of_week=1,
                start_time_utc=time(18, 0),
                end_time_utc=time(17, 0),
            )

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            UserBlock.objects.create(blocker=u1, blocked=u1)
