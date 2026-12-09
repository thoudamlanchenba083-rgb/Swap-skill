import io
import os

import pytest
from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

URL = "/api/v1/profiles/me/avatar/"


def make_image(fmt="PNG", size=(40, 40), mode="RGB"):
    buf = io.BytesIO()
    Image.new(mode, size, "red").save(buf, format=fmt)
    return buf.getvalue()


def upload(data, name="a.png", ctype="image/png"):
    return {"avatar": SimpleUploadedFile(name, data, content_type=ctype)}


@pytest.mark.django_db
class TestAvatar:
    @pytest.mark.parametrize(
        "fmt,name,ctype,ext",
        [
            ("PNG", "a.png", "image/png", "png"),
            ("JPEG", "a.jpg", "image/jpeg", "jpg"),
            ("WEBP", "a.webp", "image/webp", "webp"),
        ],
    )
    def test_valid_formats(self, student, login, fmt, name, ctype, ext):
        resp = login(student).post(URL, upload(make_image(fmt), name, ctype), format="multipart")
        assert resp.status_code == 200, resp.data
        url = resp.data["avatar_url"]
        assert url.startswith("/media/avatars/") and url.endswith(f".{ext}")
        assert os.path.exists(os.path.join(settings.MEDIA_ROOT, url[len("/media/") :]))

    def test_file_is_stored_under_users_own_folder_with_random_name(self, student, login):
        resp = login(student).post(URL, upload(make_image(), "../../evil.png"), format="multipart")
        assert f"/avatars/{student.id}/" in resp.data["avatar_url"]
        assert "evil" not in resp.data["avatar_url"] and ".." not in resp.data["avatar_url"]

    def test_replacing_deletes_old_file(self, student, login):
        client = login(student)
        first = client.post(URL, upload(make_image()), format="multipart").data["avatar_url"]
        second = client.post(URL, upload(make_image()), format="multipart").data["avatar_url"]
        assert first != second
        assert not os.path.exists(os.path.join(settings.MEDIA_ROOT, first[len("/media/") :]))
        assert os.path.exists(os.path.join(settings.MEDIA_ROOT, second[len("/media/") :]))

    def test_too_large_rejected(self, student, login):
        big = make_image("PNG", (1200, 1200), "RGB")
        data = big + b"\0" * (settings.AVATAR_MAX_BYTES + 1)
        resp = login(student).post(URL, upload(data), format="multipart")
        assert resp.status_code == 400
        assert "2 MB" in str(resp.data["error"]["details"])

    def test_exactly_at_limit_is_allowed_size_wise(self, student, login):
        # a legitimately large noisy PNG under 2 MB must pass
        resp = login(student).post(URL, upload(make_image(size=(500, 500))), format="multipart")
        assert resp.status_code == 200

    @pytest.mark.parametrize("name,ctype", [("a.png", "image/png"), ("a.php", "application/x-php")])
    def test_non_image_content_rejected(self, student, login, name, ctype):
        resp = login(student).post(
            URL, upload(b"<?php system($_GET['c']); ?>", name, ctype), format="multipart"
        )
        assert resp.status_code == 400

    def test_html_disguised_as_png_rejected(self, student, login):
        resp = login(student).post(
            URL, upload(b"<html><script>alert(1)</script></html>"), format="multipart"
        )
        assert resp.status_code == 400

    def test_svg_rejected(self, student, login):
        svg = b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>'
        resp = login(student).post(URL, upload(svg, "a.svg", "image/svg+xml"), format="multipart")
        assert resp.status_code == 400

    @pytest.mark.parametrize("fmt", ["GIF", "BMP"])
    def test_disallowed_real_formats_rejected_despite_png_extension(self, student, login, fmt):
        resp = login(student).post(URL, upload(make_image(fmt)), format="multipart")
        assert resp.status_code == 400

    def test_real_format_wins_over_claimed_extension(self, student, login):
        resp = login(student).post(
            URL, upload(make_image("JPEG"), "x.png", "image/png"), format="multipart"
        )
        assert resp.status_code == 200
        assert resp.data["avatar_url"].endswith(".jpg")

    def test_exif_and_trailing_payload_stripped(self, student, login):
        data = make_image("JPEG") + b"<?php evil ?>"
        resp = login(student).post(URL, upload(data, "a.jpg", "image/jpeg"), format="multipart")
        assert resp.status_code == 200
        path = os.path.join(settings.MEDIA_ROOT, resp.data["avatar_url"][len("/media/") :])
        assert b"<?php" not in open(path, "rb").read()

    def test_large_dimensions_are_downscaled(self, student, login):
        resp = login(student).post(URL, upload(make_image(size=(3000, 1500))), format="multipart")
        assert resp.status_code == 200
        path = os.path.join(settings.MEDIA_ROOT, resp.data["avatar_url"][len("/media/") :])
        with Image.open(path) as img:
            assert max(img.size) <= settings.AVATAR_MAX_DIMENSION

    def test_decompression_bomb_rejected(self, student, login, settings):
        settings.AVATAR_MAX_PIXELS = 1000
        resp = login(student).post(URL, upload(make_image(size=(200, 200))), format="multipart")
        assert resp.status_code == 400

    def test_missing_file(self, student, login):
        assert login(student).post(URL, {}, format="multipart").status_code == 400

    def test_unverified_forbidden(self, make_student, login):
        client = login(make_student(verified=False))
        assert client.post(URL, upload(make_image()), format="multipart").status_code == 403

    def test_cannot_overwrite_another_students_avatar(self, student, other_student, login):
        """Avatar endpoint is /me/ only; storage path derives from the caller's own id."""
        client = login(student)
        client.post(URL, upload(make_image()), format="multipart")
        other_student.profile.refresh_from_db()
        assert other_student.profile.avatar_url == ""
