import os
import unittest
from unittest.mock import patch

os.environ["DATABASE_URL"] = "sqlite:///:memory:"

import app as project_app
from config import db
from models import Role


class ProfileApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = project_app.app.app
        cls.client = cls.app.test_client()

    def setUp(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()
            db.create_all()
            db.session.add(Role(name="Member"))
            db.session.commit()
            self.member_role_id = Role.query.filter_by(name="Member").one().id

    def profile(self, username="Ada Lovelace", email="ada@plymouth.ac.uk"):
        return {
            "username": username,
            "email": email,
            "first_name": "Ada",
            "last_name": "Lovelace",
            "location": "Bath",
            "preferred_activity": "Cycling",
            "role_id": self.member_role_id,
        }

    def test_profile_crud(self):
        created = self.client.post("/api/profiles", json=self.profile())
        self.assertEqual(created.status_code, 201)
        profile_id = created.get_json()["id"]

        read = self.client.get(f"/api/profiles/{profile_id}")
        self.assertEqual(read.status_code, 200)
        self.assertEqual(read.get_json()["username"], "Ada Lovelace")

        updated_data = self.profile(username="Ada Lovelace", email="ada.updated@plymouth.ac.uk")
        updated_data["location"] = "London"
        updated = self.client.put(f"/api/profiles/{profile_id}", json=updated_data)
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.get_json()["location"], "London")

        deleted = self.client.delete(f"/api/profiles/{profile_id}")
        self.assertEqual(deleted.status_code, 204)
        self.assertEqual(self.client.get(f"/api/profiles/{profile_id}").status_code, 404)

    def test_duplicate_profile_and_missing_role(self):
        self.assertEqual(self.client.post("/api/profiles", json=self.profile()).status_code, 201)
        self.assertEqual(self.client.post("/api/profiles", json=self.profile()).status_code, 409)

        invalid = self.profile(username="Grace Hopper", email="grace@plymouth.ac.uk")
        invalid["role_id"] = 999
        self.assertEqual(self.client.post("/api/profiles", json=invalid).status_code, 400)

    def test_html_profile_page(self):
        self.client.post("/api/profiles", json=self.profile())
        response = self.client.get("/")
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content_type, "text/html; charset=utf-8")
        self.assertIn(b"Ada Lovelace", response.data)
        self.assertIn(b"ada@plymouth.ac.uk", response.data)

    @patch("auth.requests.post")
    def test_login_requires_matching_trail_profile(self, mock_post):
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = {"username": "Ada Lovelace"}

        before = self.client.post(
            "/api/auth/login",
            json={"email": "ada@plymouth.ac.uk", "password": "test"},
        )
        self.assertEqual(before.status_code, 404)

        self.client.post("/api/profiles", json=self.profile())
        after = self.client.post(
            "/api/auth/login",
            json={"email": "ada@plymouth.ac.uk", "password": "test"},
        )
        self.assertEqual(after.status_code, 200)
        self.assertEqual(after.get_json()["role"], "Member")


if __name__ == "__main__":
    unittest.main()
