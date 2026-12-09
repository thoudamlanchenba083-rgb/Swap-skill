import uuid

import pytest
from django.utils import timezone

from apps.exchanges import services
from apps.exchanges.models import ExchangeRequest, ExchangeRequestSkill
from apps.moderation.models import UserBlock
from apps.notifications.models import Notification

pytestmark = pytest.mark.django_db
URL = "/api/v1/requests/"


def detail(pk):
    return f"{URL}{pk}/"


def make_request(sender, receiver, status="pending"):
    return ExchangeRequest.objects.create(sender=sender, receiver=receiver, status=status)


# ------------------------------------------------------------------------- create
def test_create_request_success(api, me, peer, payload):
    resp = api.post(URL, payload, format="json")
    assert resp.status_code == 201, resp.content
    body = resp.json()
    assert body["status"] == "pending"
    assert body["sender"]["id"] == str(me.id)
    assert body["receiver"]["full_name"] == "Peer Student"
    assert "email" not in body["sender"]
    assert {s["direction"] for s in body["exchange_request_skills"]} == {
        "sender_teaches",
        "receiver_teaches",
    }
    assert ExchangeRequestSkill.objects.filter(request_id=body["id"]).count() == 2


def test_create_writes_notification_for_receiver(api, me, peer, payload):
    resp = api.post(URL, payload, format="json")
    note = Notification.objects.get()
    assert note.recipient_id == peer.id
    assert note.actor_id == me.id
    assert note.notification_type == "request_received"
    assert note.reference_type == "exchange_request"
    assert str(note.reference_id) == resp.json()["id"]


def test_create_requires_authentication(anon, payload):
    resp = anon.post(URL, payload, format="json")
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "UNAUTHORIZED"


def test_create_requires_verified_student(make_student, client_for, payload):
    unverified = make_student("Unverified", verified=False)
    resp = client_for(unverified).post(URL, payload, format="json")
    assert resp.status_code == 403


def test_self_request_rejected(api, me, python_skill):
    py, _ = python_skill
    body = {
        "receiver_id": str(me.id),
        "exchange_request_skills": [{"skill_id": str(py), "direction": "sender_teaches"}],
    }
    resp = api.post(URL, body, format="json")
    assert resp.status_code == 400
    assert "receiver_id" in resp.json()["error"]["details"]
    assert not ExchangeRequest.objects.exists()


def test_unknown_or_unverified_receiver_rejected(api, make_student, payload):
    payload["receiver_id"] = str(make_student("Ghost", verified=False).id)
    assert api.post(URL, payload, format="json").status_code == 400
    payload["receiver_id"] = "00000000-0000-0000-0000-000000000000"
    assert api.post(URL, payload, format="json").status_code == 400
    payload["receiver_id"] = "not-a-uuid"
    assert api.post(URL, payload, format="json").status_code == 400


@pytest.mark.parametrize("blocker_is_sender", [True, False])
def test_blocked_pair_rejected_in_either_direction(api, me, peer, payload, blocker_is_sender):
    blocker, blocked = (me, peer) if blocker_is_sender else (peer, me)
    UserBlock.objects.create(blocker=blocker, blocked=blocked)
    assert api.post(URL, payload, format="json").status_code == 400
    assert not ExchangeRequest.objects.exists()


def test_duplicate_pending_same_direction_rejected(api, payload):
    assert api.post(URL, payload, format="json").status_code == 201
    resp = api.post(URL, payload, format="json")
    assert resp.status_code == 400
    assert ExchangeRequest.objects.count() == 1


def test_pending_in_reverse_direction_also_blocks(api, me, peer, payload):
    make_request(peer, me)
    assert api.post(URL, payload, format="json").status_code == 400


@pytest.mark.parametrize("final", ["rejected", "cancelled", "accepted"])
def test_new_request_allowed_after_terminal_state(api, me, peer, payload, final):
    make_request(me, peer, status=final)
    assert api.post(URL, payload, format="json").status_code == 201


def test_skills_required_and_validated(api, peer, python_skill, payload):
    py, fig = python_skill
    base = {"receiver_id": str(peer.id)}
    assert api.post(URL, base, format="json").status_code == 400
    assert api.post(URL, {**base, "exchange_request_skills": []}, format="json").status_code == 400

    bad_direction = [{"skill_id": str(py), "direction": "sideways"}]
    assert (
        api.post(URL, {**base, "exchange_request_skills": bad_direction}, format="json").status_code
        == 400
    )

    unknown = [{"skill_id": "00000000-0000-0000-0000-000000000000", "direction": "sender_teaches"}]
    assert (
        api.post(URL, {**base, "exchange_request_skills": unknown}, format="json").status_code
        == 400
    )

    entry = {"skill_id": str(py), "direction": "sender_teaches"}
    dup = {**base, "exchange_request_skills": [entry, entry]}
    assert api.post(URL, dup, format="json").status_code == 400
    assert not ExchangeRequest.objects.exists()


def test_teacher_must_offer_the_skill(api, peer, python_skill):
    py, fig = python_skill
    swapped = {
        "receiver_id": str(peer.id),
        "exchange_request_skills": [
            {"skill_id": str(fig), "direction": "sender_teaches"},  # sender does not offer Figma
        ],
    }
    resp = api.post(URL, swapped, format="json")
    assert resp.status_code == 400
    assert "do not offer" in resp.json()["error"]["message"]


# --------------------------------------------------------------------------- list
def test_list_returns_only_own_requests_with_box_and_status_filters(api, me, peer, make_student):
    third = make_student("Third")
    sent = make_request(me, peer)
    received = make_request(peer, me, status="rejected")
    make_request(peer, third)  # unrelated to `me`

    ids = lambda params: {r["id"] for r in api.get(URL, params).json()["results"]}  # noqa: E731
    assert ids({}) == {str(sent.id), str(received.id)}
    assert ids({"box": "sent"}) == {str(sent.id)}
    assert ids({"box": "received"}) == {str(received.id)}
    assert ids({"status": "rejected"}) == {str(received.id)}
    assert ids({"box": "sent", "status": "rejected"}) == set()


def test_list_invalid_filters_return_400(api):
    assert api.get(URL, {"box": "outbox"}).status_code == 400
    assert api.get(URL, {"status": "maybe"}).status_code == 400


def test_list_is_paginated_and_requires_auth(api, anon, me, make_student):
    for _ in range(3):
        make_request(me, make_student())
    body = api.get(URL, {"page_size": 2}).json()
    assert body["count"] == 3 and len(body["results"]) == 2 and body["next"]
    assert anon.get(URL).status_code == 401


def test_list_does_not_run_per_row_queries(api, me, make_student, django_assert_max_num_queries):
    for _ in range(5):
        make_request(me, make_student())
    with django_assert_max_num_queries(8):
        assert api.get(URL).status_code == 200


# ------------------------------------------------------------------------- detail
def test_detail_visible_to_participants_and_admin_only(
    api, me, peer, make_student, client_for, admin_user
):
    obj = make_request(me, peer)
    assert api.get(detail(obj.id)).status_code == 200
    assert client_for(peer).get(detail(obj.id)).status_code == 200
    assert client_for(make_student("Stranger")).get(detail(obj.id)).status_code == 403
    assert client_for(admin_user).get(detail(obj.id)).status_code == 200


def test_detail_unknown_id_404_and_anon_401(api, anon, me, peer):
    assert api.get(detail("00000000-0000-0000-0000-000000000000")).status_code == 404
    assert anon.get(detail(make_request(me, peer).id)).status_code == 401


def test_admin_cannot_patch(me, peer, client_for, admin_user):
    obj = make_request(me, peer)
    resp = client_for(admin_user).patch(detail(obj.id), {"action": "cancel"}, format="json")
    assert resp.status_code == 403


# -------------------------------------------------------------------- transitions
def test_receiver_accepts(me, peer, client_for):
    obj = make_request(me, peer)
    resp = client_for(peer).patch(detail(obj.id), {"action": "accept"}, format="json")
    assert resp.status_code == 200, resp.content
    assert resp.json()["status"] == "accepted"
    obj.refresh_from_db()
    assert obj.status == "accepted" and obj.responded_at is not None
    note = Notification.objects.get()
    assert (note.recipient_id, note.actor_id) == (me.id, peer.id)
    assert note.notification_type == "request_accepted"


def test_receiver_rejects(me, peer, client_for):
    obj = make_request(me, peer)
    resp = client_for(peer).patch(detail(obj.id), {"action": "reject"}, format="json")
    assert resp.status_code == 200
    obj.refresh_from_db()
    assert obj.status == "rejected" and obj.responded_at is not None
    assert Notification.objects.get().notification_type == "request_rejected"


def test_sender_cancels(api, me, peer):
    obj = make_request(me, peer)
    resp = api.patch(detail(obj.id), {"action": "cancel"}, format="json")
    assert resp.status_code == 200
    obj.refresh_from_db()
    assert obj.status == "cancelled" and obj.responded_at is None
    note = Notification.objects.get()
    assert (note.recipient_id, note.notification_type) == (peer.id, "request_cancelled")


@pytest.mark.parametrize(
    ("action", "actor"),
    [("accept", "sender"), ("reject", "sender"), ("cancel", "receiver")],
)
def test_wrong_party_gets_403_and_nothing_changes(me, peer, client_for, action, actor):
    obj = make_request(me, peer)
    user = me if actor == "sender" else peer
    resp = client_for(user).patch(detail(obj.id), {"action": action}, format="json")
    assert resp.status_code == 403
    obj.refresh_from_db()
    assert obj.status == "pending"
    assert not Notification.objects.exists()


@pytest.mark.parametrize("action", ["accept", "reject", "cancel"])
def test_non_participant_gets_403(me, peer, make_student, client_for, action):
    obj = make_request(me, peer)
    resp = client_for(make_student("Stranger")).patch(
        detail(obj.id), {"action": action}, format="json"
    )
    assert resp.status_code == 403


@pytest.mark.parametrize("terminal", ["accepted", "rejected", "cancelled"])
@pytest.mark.parametrize(
    ("action", "actor"), [("accept", "receiver"), ("reject", "receiver"), ("cancel", "sender")]
)
def test_terminal_states_are_final(me, peer, client_for, terminal, action, actor):
    obj = make_request(me, peer, status=terminal)
    user = peer if actor == "receiver" else me
    resp = client_for(user).patch(detail(obj.id), {"action": action}, format="json")
    assert resp.status_code == 400
    assert resp.json()["error"]["code"] == "VALIDATION_ERROR"
    obj.refresh_from_db()
    assert obj.status == terminal
    assert not Notification.objects.exists()


def test_invalid_or_missing_action_is_400(api, me, peer):
    obj = make_request(me, peer)
    assert api.patch(detail(obj.id), {"action": "approve"}, format="json").status_code == 400
    assert api.patch(detail(obj.id), {}, format="json").status_code == 400
    assert api.patch(detail(obj.id), {"status": "accepted"}, format="json").status_code == 400


def test_patch_unknown_request_404_and_anon_401(api, anon, me, peer):
    missing = "00000000-0000-0000-0000-000000000000"
    assert api.patch(detail(missing), {"action": "cancel"}, format="json").status_code == 404
    obj = make_request(me, peer)
    assert anon.patch(detail(obj.id), {"action": "cancel"}, format="json").status_code == 401


def test_patch_ignores_other_fields(api, me, peer):
    obj = make_request(me, peer)
    api.patch(
        detail(obj.id), {"action": "cancel", "message": "hacked", "sender": "x"}, format="json"
    )
    obj.refresh_from_db()
    assert obj.message == "" and obj.sender_id == me.id


# --------------------------------------------------------------------- atomicity
def test_status_change_rolls_back_if_notification_fails(me, peer, monkeypatch):
    obj = make_request(me, peer)

    def boom(**kwargs):
        raise RuntimeError("notification store down")

    monkeypatch.setattr(services, "_notify", boom)
    with pytest.raises(RuntimeError):
        services.apply_action(request_id=obj.id, actor=peer, action="accept")
    obj.refresh_from_db()
    assert obj.status == "pending" and obj.responded_at is None


def test_create_rolls_back_if_notification_fails(me, peer, payload, monkeypatch):
    def boom(**kwargs):
        raise RuntimeError("notification store down")

    monkeypatch.setattr(services, "_notify", boom)
    entries = [
        {"skill_id": uuid.UUID(s["skill_id"]), "direction": s["direction"]}
        for s in payload["exchange_request_skills"]
    ]
    with pytest.raises(RuntimeError):
        services.create_request(sender=me, receiver_id=peer.id, message="", entries=entries)
    assert not ExchangeRequest.objects.exists()
    assert not ExchangeRequestSkill.objects.exists()


def test_responded_at_is_recent(me, peer):
    obj = make_request(me, peer)
    before = timezone.now()
    services.apply_action(request_id=obj.id, actor=peer, action="accept")
    obj.refresh_from_db()
    assert obj.responded_at >= before
