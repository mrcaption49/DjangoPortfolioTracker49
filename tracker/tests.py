from datetime import date
from django.contrib.auth.models import User
from django.test import TestCase
from .models import FixedDeposit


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


class InterestTests(TestCase):
    def test_matches_page_figures(self):
        expected = {12: 602822, 4: 602241, 2: 601387, 1: 599731, 0: 593836, -4: 593836, -12: 593351}
        for n, value in expected.items():
            fd = FixedDeposit(principal=500000, rate=6.25, start_date=date(2026, 3, 14), years=3, compounding=n)
            self.assertEqual(fd.maturity_value, value, n)


class LogoutTests(TestCase):
    def test_logout(self):
        self.client.force_login(User.objects.create_user("c", password="pw-12345"))
        self.assertContains(self.client.get("/"), 'action="/logout/"')
        self.assertRedirects(self.client.post("/logout/"), "/login/")
        self.assertEqual(self.client.get("/api/items/").status_code, 302)


class SignupTests(TestCase):
    def test_signup_gives_private_non_staff_account(self):
        owner = User.objects.create_user("owner", password="pw-12345")
        FixedDeposit.objects.create(owner=owner, uid="fd1", bank="SBI", principal=1000, rate=5, start_date=date(2026, 1, 1))
        self.assertContains(self.client.get("/login/"), "/signup/")
        self.assertContains(self.client.get("/signup/"), "Create account")
        data = {"username": "newbie", "password1": "Green-Coin-4821", "password2": "Green-Coin-4821"}
        self.assertRedirects(self.client.post("/signup/", data), "/")
        self.assertFalse(User.objects.get(username="newbie").is_staff)
        self.assertEqual(self.client.get("/api/items/").json()["items"], [])

    def test_signup_can_be_closed(self):
        with self.settings(ALLOW_SIGNUP=False):
            self.assertEqual(self.client.get("/signup/").status_code, 404)


class MutualFundTests(TestCase):
    def test_add_list_and_delete_fund(self):
        self.client.force_login(User.objects.create_superuser("m", "m@x.com", "pw-12345"))
        body = {"type": "mf", "bank": "HDFC", "name": "Index Fund", "cat": "Index", "inv": 1000, "cur": 900, "sip": 0}
        self.assertEqual(self.client.put("/api/items/mf1/", body, "application/json").status_code, 200)
        item = self.client.get("/api/items/").json()["items"][0]
        self.assertEqual((item["type"], item["cur"]), ("mf", 900.0))
        self.assertEqual(self.client.get("/admin/tracker/mutualfund/").status_code, 200)
        self.client.delete("/api/items/mf1/")
        self.assertEqual(self.client.get("/api/items/").json()["items"], [])


class EpfGoldTests(TestCase):
    def test_add_list_and_admin(self):
        self.client.force_login(User.objects.create_superuser("g", "g@x.com", "pw-12345"))
        bodies = {"epf1": {"type": "epf", "bank": "Job", "bal": 1000, "emp": 100, "er": 50, "r": 8},
                  "gold1": {"type": "gold", "bank": "Locker", "kind": "Jewellery", "grams": 5.5,
                            "purity": "22K", "paid": 40000, "rate": 8000}}
        for uid, body in bodies.items():
            self.assertEqual(self.client.put(f"/api/items/{uid}/", body, "application/json").status_code, 200)
        self.assertEqual({i["type"] for i in self.client.get("/api/items/").json()["items"]}, {"epf", "gold"})
        for name in ("epfaccount", "goldholding"):
            self.assertEqual(self.client.get(f"/admin/tracker/{name}/").status_code, 200)
