"""Checks for Feature 2 (tags).

Black-box on purpose: it only uses the pages, so any sensible schema passes.
Copy into the repo's tests/ folder, delete instance/flaskr.sqlite if needed, and run pytest.
"""
import re

import pytest


def shown_tags(client, path="/1"):
    return sorted(set(re.findall(r"[?&]tag=([\w-]+)", client.get(path).data.decode())))


def test_create_with_tags_saves_clean_names(client, auth):
    auth.login()
    client.post("/create", data={"title": "t", "body": "b", "tags": " Python, python ,Flask,, "})
    assert shown_tags(client, "/2") == ["flask", "python"]


def test_at_most_five_tags(client, auth):
    auth.login()
    client.post("/create", data={"title": "t", "body": "b", "tags": "a,b,c,d,e,f,g"})
    assert len(shown_tags(client, "/2")) == 5


def test_create_without_tags_still_works(client, auth):
    auth.login()
    assert client.post("/create", data={"title": "t", "body": "b"}).status_code == 302
    assert shown_tags(client, "/2") == []


def test_update_replaces_the_tags(client, auth):
    auth.login()
    client.post("/1/update", data={"title": "x", "body": "y", "tags": "one,two"})
    client.post("/1/update", data={"title": "x", "body": "y", "tags": "two,three"})
    assert shown_tags(client) == ["three", "two"]


def test_edit_form_shows_current_tags(client, auth):
    auth.login()
    client.post("/1/update", data={"title": "x", "body": "y", "tags": "one,two"})
    form = client.get("/1/update").data
    assert b"one" in form and b"two" in form


def test_tags_are_linked_on_the_home_page(client, auth):
    auth.login()
    client.post("/1/update", data={"title": "x", "body": "y", "tags": "python"})
    assert "python" in shown_tags(client, "/")


def test_filter_by_tag(client, auth):
    auth.login()
    client.post("/create", data={"title": "tagged post", "body": "b", "tags": "python"})
    data = client.get("/?tag=python").data
    assert b"tagged post" in data
    assert b"test title" not in data


def test_filter_ignores_case(client, auth):
    auth.login()
    client.post("/create", data={"title": "tagged post", "body": "b", "tags": "python"})
    assert b"tagged post" in client.get("/?tag=PYTHON").data


def test_unknown_tag_shows_nothing(client):
    assert b"test title" not in client.get("/?tag=nope").data


def test_tag_and_search_work_together(client, auth):
    if b'name="q"' not in client.get("/").data:
        pytest.skip("search is not built")
    auth.login()
    client.post("/create", data={"title": "alpha", "body": "b", "tags": "python"})
    client.post("/create", data={"title": "beta", "body": "b", "tags": "python"})
    data = client.get("/?tag=python&q=alpha").data
    assert b"alpha" in data and b"beta" not in data


def test_filter_works_with_pages(client, auth):
    auth.login()
    for n in range(10):
        client.post("/create", data={"title": f"item {n}", "body": "b", "tags": "bulk"})
    data = client.get("/?tag=bulk").data
    assert b"Page 1 of 2" in data
    assert b"tag=bulk" in data


def test_deleting_a_post_leaves_nothing_behind(client, auth):
    auth.login()
    client.post("/1/update", data={"title": "x", "body": "y", "tags": "gone"})
    client.post("/1/delete")
    response = client.get("/?tag=gone")
    assert response.status_code == 200
    assert b"test title" not in response.data
