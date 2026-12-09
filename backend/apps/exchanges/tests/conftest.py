import pytest
from rest_framework.test import APIClient

from apps.skills.tests.conftest import *  # noqa: F401,F403  (share Phase 4 fixtures)


@pytest.fixture
def client_for():
    def _client(user):
        client = APIClient()
        client.force_authenticate(user)
        return client

    return _client


@pytest.fixture
def peer(make_student):
    return make_student("Peer Student")


@pytest.fixture
def python_skill(give_skill, me, peer, categories):
    """`me` offers Python; `peer` offers Figma. Returns (python_id, figma_id)."""
    py = give_skill(me, "Python", "offered", 4, categories["prog"])
    fig = give_skill(peer, "Figma", "offered", 4, categories["design"])
    return py.skill_id, fig.skill_id


@pytest.fixture
def payload(peer, python_skill):
    py, fig = python_skill
    return {
        "receiver_id": str(peer.id),
        "message": "Swap Python for Figma?",
        "exchange_request_skills": [
            {"skill_id": str(py), "direction": "sender_teaches"},
            {"skill_id": str(fig), "direction": "receiver_teaches"},
        ],
    }
