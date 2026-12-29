from django.contrib.auth.models import User
from django.test import TestCase


class ApiTests(TestCase):
    def test_add_list_delete_and_admin(self):
        self.assertEqual(self.client.get("/api/items/").status_code, 302)
        self.client.force_login(User.objects.create_superuser("a", "a@x.com", "pw"))
        fd = {"bank": "SBI", "nick": "", "p": 500000, "r": 6.25, "start": "2026-03-14", "y": 1, "m": 0, "d": 0, "n": 4}
        sav = {"type": "sav", "bank": "ICICI", "nick": "", "bal": 1000, "r": 3}
        for uid, body in (("fd1", fd), ("sav1", sav)):
            self.assertEqual(self.client.put(f"/api/items/{uid}/", body, "application/json").status_code, 200)
        self.assertEqual(len(self.client.get("/api/items/").json()["items"]), 2)
        for url in ("/", "/admin/tracker/fixeddeposit/", "/admin/tracker/savingsaccount/"):
            self.assertEqual(self.client.get(url).status_code, 200)
        self.client.delete("/api/items/fd1/")
        self.assertEqual(len(self.client.get("/api/items/").json()["items"]), 1)


class LoginTests(TestCase):
    def test_login_page_and_redirect(self):
        User.objects.create_superuser("b", "b@x.com", "pw-12345")
        self.assertRedirects(self.client.get("/"), "/login/?next=/")
        for url in ("/login/", "/admin/login/"):
            self.assertTemplateUsed(self.client.get(url), "tracker/login.html")
        self.assertContains(self.client.post("/login/", {"username": "b", "password": "no"}), "Wrong username")
        self.assertRedirects(self.client.post("/login/", {"username": "b", "password": "pw-12345"}), "/")
