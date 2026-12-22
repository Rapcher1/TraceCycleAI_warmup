"""Automated tests for the task list app (Person 5).

Run from the project root:   pytest tests/

These tests only use HTTP requests through Flask's test client, so they do not
depend on how db.py is written. They need DATABASE_URL and SECRET_KEY set
(see .env.example). Point DATABASE_URL at a throwaway database, NOT the live one.
Every test registers fresh users with unique emails, so no cleanup is needed.
"""
import os
import re
import sys
import uuid

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# --------------------------------------------------------------------------
# Fixtures and helpers
# --------------------------------------------------------------------------
def _load_app():
    """Support both `create_app()` factories and a module-level `app`."""
    import app as app_module
    if hasattr(app_module, "create_app"):
        flask_app = app_module.create_app()
    else:
        flask_app = app_module.app
    flask_app.config["TESTING"] = True
    return flask_app


@pytest.fixture(scope="session")
def flask_app():
    return _load_app()


@pytest.fixture()
def client(flask_app):
    return flask_app.test_client()


def new_email():
    return f"user-{uuid.uuid4().hex[:10]}@example.com"


PASSWORD = "Secret123!"


def register(client, email=None, password=PASSWORD):
    email = email or new_email()
    resp = client.post(
        "/", data={"email": email, "password": password, "action": "register"},
        follow_redirects=True)
    return email, resp


def login(client, email, password=PASSWORD):
    return client.post(
        "/", data={"email": email, "password": password, "action": "login"},
        follow_redirects=True)


def logged_in_client(flask_app):
    """A fresh client with a freshly registered, logged-in user."""
    c = flask_app.test_client()
    email, _ = register(c)
    return c, email


def dashboard(client):
    return client.get("/dashboard").get_data(as_text=True)


def list_ids(html):
    return [int(x) for x in re.findall(r"/lists/(\d+)/rename", html)]


def item_ids_by_content(html):
    """Map item text -> item id, read from the edit forms on the dashboard."""
    pairs = re.findall(
        r'/items/(\d+)/edit.*?name="content"\s+value="([^"]*)"', html, re.S)
    return {content: int(i) for i, content in pairs}


def make_list(client, title):
    client.post("/lists/create", data={"title": title})
    return list_ids(dashboard(client))[-1]


def add_item(client, list_id, content):
    client.post(f"/lists/{list_id}/items/add", data={"content": content})
    return item_ids_by_content(dashboard(client)).get(content)


# --------------------------------------------------------------------------
# Authentication
# --------------------------------------------------------------------------
def test_dashboard_requires_login(client):
    resp = client.get("/dashboard")
    assert resp.status_code in (301, 302, 401)
    if resp.status_code in (301, 302):
        assert "/dashboard" not in resp.headers["Location"]


def test_register_then_reach_dashboard(client):
    _, resp = register(client)
    assert resp.status_code == 200
    assert client.get("/dashboard").status_code == 200


def test_register_empty_fields_rejected(client):
    resp = client.post("/", data={"email": "", "password": "", "action": "register"},
                       follow_redirects=True)
    assert resp.status_code == 200
    assert client.get("/dashboard").status_code != 200  # still logged out


def test_register_invalid_email_rejected(client):
    _, resp = register(client, email="not-an-email")
    assert client.get("/dashboard").status_code != 200


def test_register_short_password_rejected(client):
    _, resp = register(client, password="123")
    assert client.get("/dashboard").status_code != 200


def test_duplicate_email_rejected(flask_app):
    first = flask_app.test_client()
    email, _ = register(first)
    second = flask_app.test_client()
    _, resp = register(second, email=email)
    assert resp.status_code == 200
    assert "already" in resp.get_data(as_text=True).lower()
    assert second.get("/dashboard").status_code != 200


def test_login_wrong_password_rejected(flask_app):
    c = flask_app.test_client()
    email, _ = register(c)
    c.get("/logout")
    other = flask_app.test_client()
    resp = login(other, email, password="WrongPassword!")
    assert "invalid" in resp.get_data(as_text=True).lower()
    assert other.get("/dashboard").status_code != 200


def test_login_unknown_user_rejected(client):
    resp = login(client, new_email())
    assert "invalid" in resp.get_data(as_text=True).lower()


def test_login_empty_fields_rejected(client):
    resp = client.post("/", data={"email": "", "password": "", "action": "login"},
                       follow_redirects=True)
    assert resp.status_code == 200
    assert client.get("/dashboard").status_code != 200


def test_login_after_register_works(flask_app):
    c = flask_app.test_client()
    email, _ = register(c)
    c.get("/logout")
    other = flask_app.test_client()
    login(other, email)
    assert other.get("/dashboard").status_code == 200


def test_session_persists_across_requests(flask_app):
    c, _ = logged_in_client(flask_app)
    for _ in range(3):
        assert c.get("/dashboard").status_code == 200


def test_logout_ends_session(flask_app):
    c, _ = logged_in_client(flask_app)
    c.get("/logout")
    assert c.get("/dashboard").status_code != 200


# --------------------------------------------------------------------------
# Lists
# --------------------------------------------------------------------------
def test_create_list_appears_on_dashboard(flask_app):
    c, _ = logged_in_client(flask_app)
    make_list(c, "Groceries")
    assert "Groceries" in dashboard(c)


def test_create_list_blank_title_rejected(flask_app):
    c, _ = logged_in_client(flask_app)
    c.post("/lists/create", data={"title": "   "})
    assert list_ids(dashboard(c)) == []


def test_rename_list(flask_app):
    c, _ = logged_in_client(flask_app)
    lid = make_list(c, "Old name")
    c.post(f"/lists/{lid}/rename", data={"title": "New name"})
    html = dashboard(c)
    assert "New name" in html and "Old name" not in html


def test_rename_list_blank_title_rejected(flask_app):
    c, _ = logged_in_client(flask_app)
    lid = make_list(c, "Keep me")
    c.post(f"/lists/{lid}/rename", data={"title": ""})
    assert "Keep me" in dashboard(c)


def test_delete_list_removes_its_items(flask_app):
    c, _ = logged_in_client(flask_app)
    lid = make_list(c, "Temp list")
    add_item(c, lid, "temp item")
    c.post(f"/lists/{lid}/delete")
    html = dashboard(c)
    assert "Temp list" not in html and "temp item" not in html


def test_delete_list_has_confirm_prompt(flask_app):
    c, _ = logged_in_client(flask_app)
    make_list(c, "Confirm me")
    assert "confirm(" in dashboard(c)


# --------------------------------------------------------------------------
# Items
# --------------------------------------------------------------------------
def test_add_item(flask_app):
    c, _ = logged_in_client(flask_app)
    lid = make_list(c, "L")
    assert add_item(c, lid, "buy milk") is not None


def test_add_item_blank_rejected(flask_app):
    c, _ = logged_in_client(flask_app)
    lid = make_list(c, "L")
    c.post(f"/lists/{lid}/items/add", data={"content": "  "})
    assert item_ids_by_content(dashboard(c)) == {}


def test_edit_item(flask_app):
    c, _ = logged_in_client(flask_app)
    lid = make_list(c, "L")
    iid = add_item(c, lid, "before")
    c.post(f"/items/{iid}/edit", data={"content": "after"})
    items = item_ids_by_content(dashboard(c))
    assert "after" in items and "before" not in items


def test_edit_item_blank_rejected(flask_app):
    c, _ = logged_in_client(flask_app)
    lid = make_list(c, "L")
    iid = add_item(c, lid, "stay")
    c.post(f"/items/{iid}/edit", data={"content": ""})
    assert "stay" in item_ids_by_content(dashboard(c))


def test_delete_item(flask_app):
    c, _ = logged_in_client(flask_app)
    lid = make_list(c, "L")
    iid = add_item(c, lid, "remove me")
    c.post(f"/items/{iid}/delete")
    assert "remove me" not in item_ids_by_content(dashboard(c))


def test_open_counter_updates_on_toggle(flask_app):
    c, _ = logged_in_client(flask_app)
    lid = make_list(c, "L")
    a = add_item(c, lid, "one")
    add_item(c, lid, "two")
    assert "2 open" in dashboard(c)
    c.post(f"/items/{a}/toggle")
    assert "1 open" in dashboard(c)
    c.post(f"/items/{a}/toggle")  # toggling back reopens it
    assert "2 open" in dashboard(c)


def test_done_items_sorted_below_open_items(flask_app):
    c, _ = logged_in_client(flask_app)
    lid = make_list(c, "L")
    first = add_item(c, lid, "aaa-first-done")
    add_item(c, lid, "bbb-second-open")
    c.post(f"/items/{first}/toggle")
    html = dashboard(c)
    assert html.index("bbb-second-open") < html.index("aaa-first-done")


def test_done_items_are_styled(flask_app):
    c, _ = logged_in_client(flask_app)
    lid = make_list(c, "L")
    iid = add_item(c, lid, "style me")
    c.post(f"/items/{iid}/toggle")
    assert "done-text" in dashboard(c)


# --------------------------------------------------------------------------
# Security: users must never reach each other's data by changing IDs in URLs
# --------------------------------------------------------------------------
@pytest.fixture()
def two_users(flask_app):
    alice, _ = logged_in_client(flask_app)
    bob, _ = logged_in_client(flask_app)
    lid = make_list(alice, "Alice private list")
    iid = add_item(alice, lid, "alice secret item")
    return alice, bob, lid, iid


def test_user_cannot_see_other_users_data(two_users):
    alice, bob, _, _ = two_users
    html = dashboard(bob)
    assert "Alice private list" not in html
    assert "alice secret item" not in html


@pytest.mark.parametrize("path_template, data", [
    ("/lists/{lid}/rename", {"title": "HACKED"}),
    ("/lists/{lid}/delete", {}),
    ("/lists/{lid}/items/add", {"content": "HACKED"}),
    ("/items/{iid}/edit", {"content": "HACKED"}),
    ("/items/{iid}/toggle", {}),
    ("/items/{iid}/delete", {}),
])
def test_url_tampering_is_blocked(two_users, path_template, data):
    alice, bob, lid, iid = two_users
    resp = bob.post(path_template.format(lid=lid, iid=iid), data=data)
    assert resp.status_code in (403, 404)

    # Alice's data must be exactly as she left it.
    html = dashboard(alice)
    assert "Alice private list" in html
    assert "alice secret item" in html
    assert "HACKED" not in html
    assert "1 open" in html


def test_nonexistent_ids_return_404(flask_app):
    c, _ = logged_in_client(flask_app)
    assert c.post("/lists/999999999/delete").status_code == 404
    assert c.post("/items/999999999/toggle").status_code == 404


def test_logged_out_user_cannot_post(client):
    resp = client.post("/lists/create", data={"title": "sneaky"})
    assert resp.status_code in (301, 302, 401)


# --------------------------------------------------------------------------
# Persistence and mobile view
# --------------------------------------------------------------------------
def test_same_account_sees_same_data_in_two_browsers(flask_app):
    browser_a = flask_app.test_client()
    email, _ = register(browser_a)
    lid = make_list(browser_a, "Synced list")
    add_item(browser_a, lid, "synced item")

    browser_b = flask_app.test_client()
    login(browser_b, email)
    html = dashboard(browser_b)
    assert "Synced list" in html and "synced item" in html


def test_pages_include_mobile_viewport(client):
    html = client.get("/").get_data(as_text=True)
    assert 'name="viewport"' in html


def test_login_page_has_one_complete_account_form(client):
    html = client.get("/").get_data(as_text=True)
    assert html.count('name="email"') == 1
    assert html.count('name="password"') == 1
    assert 'name="action" value="login"' in html
    assert 'name="action" value="register"' in html


def test_about_tracecycle_is_visible_when_logged_in_and_out(client, flask_app):
    assert "About TraceCycle" in client.get("/").get_data(as_text=True)

    authenticated_client, _ = logged_in_client(flask_app)
    assert "About TraceCycle" in dashboard(authenticated_client)


def test_health_endpoint_reports_ok(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}
