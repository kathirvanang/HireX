import os
import shutil
import tempfile
from unittest.mock import patch

from django.test import override_settings
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile

from rest_framework.test import APITestCase
from rest_framework.authtoken.models import Token

from .models import Resume, ResumeAnalysis, RoadmapProgress


class ResumeAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="resumeuser",
            password="TestPass@123"
        )

        self.other_user = User.objects.create_user(
            username="otheruser",
            password="TestPass@123"
        )

        self.token = Token.objects.create(user=self.user)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.token.key}"
        )

        self.media_dir = tempfile.mkdtemp()
        self.settings_override = override_settings(
            MEDIA_ROOT=self.media_dir
        )
        self.settings_override.enable()

        self.addCleanup(self.settings_override.disable)
        self.addCleanup(shutil.rmtree, self.media_dir, True)

        self.upload_url = "/api/resumes/upload/"
        self.latest_url = "/api/resumes/latest-analysis/"
        self.history_url = "/api/resumes/history/"
        self.progress_url = "/api/resumes/roadmap-progress/"

    def create_resume(self, user=None):
        user = user or self.user

        resume = Resume.objects.create(
            user=user,
            file=SimpleUploadedFile(
                "resume.pdf",
                b"Test resume content",
                content_type="application/pdf"
            )
        )

        return resume

    def create_analysis(self, resume):
        return ResumeAnalysis.objects.create(
            resume=resume,
            extracted_text="Python Django React developer",
            extracted_name="Test User",
            extracted_email="test@example.com",
            skills=["Python", "Django", "React.js"],
            education=["BCA"],
            projects=["HireX"],
            certifications=[],
            experience=[],
            strengths=["Technical skills"],
            suggestions=["Add experience"],
            resume_score=75
        )

    # UPLOAD TESTS

    @patch("resumes.views.analyze_resume")
    @patch("resumes.views.extract_resume_text")
    def test_resume_upload_success(self, mock_extract, mock_analyze):

        mock_extract.return_value = "Python Django developer"

        mock_analyze.return_value = {
            "name": "Test User",
            "email": "test@example.com",
            "skills": ["Python", "Django"],
            "education": ["BCA"],
            "projects": ["HireX"],
            "certifications": [],
            "experience": [],
            "strengths": ["Good skills"],
            "suggestions": ["Add experience"],
            "resume_score": 80
        }

        file = SimpleUploadedFile(
            "resume.pdf",
            b"Sample PDF content",
            content_type="application/pdf"
        )

        response = self.client.post(
            self.upload_url,
            {"file": file},
            format="multipart"
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Resume.objects.filter(user=self.user).count(), 1)
        self.assertEqual(ResumeAnalysis.objects.count(), 1)

        mock_extract.assert_called_once()
        mock_analyze.assert_called_once()

    def test_upload_without_file(self):
        response = self.client.post(
            self.upload_url,
            {},
            format="multipart"
        )

        self.assertEqual(response.status_code, 400)

    def test_upload_requires_authentication(self):
        self.client.credentials()

        response = self.client.post(self.upload_url, {})

        self.assertEqual(response.status_code, 401)

    # ANALYSIS TESTS

    def test_get_resume_analysis(self):
        resume = self.create_resume()
        self.create_analysis(resume)

        response = self.client.get(
            f"/api/resumes/{resume.id}/analysis/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["name"], "Test User")
        self.assertEqual(response.data["resume_score"], 75)

    def test_user_cannot_access_other_resume(self):
        resume = self.create_resume(self.other_user)
        self.create_analysis(resume)

        response = self.client.get(
            f"/api/resumes/{resume.id}/analysis/"
        )

        self.assertEqual(response.status_code, 404)

    def test_latest_analysis(self):
        resume = self.create_resume()
        self.create_analysis(resume)

        response = self.client.get(self.latest_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["name"], "Test User")

    def test_latest_analysis_without_resume(self):
        response = self.client.get(self.latest_url)

        self.assertEqual(response.status_code, 404)

    # HISTORY TESTS

    def test_resume_history(self):
        resume = self.create_resume()
        self.create_analysis(resume)

        response = self.client.get(self.history_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(
            response.data["results"][0]["resume_score"], 75
        )

    def test_resume_history_user_isolation(self):
        resume = self.create_resume(self.other_user)
        self.create_analysis(resume)

        response = self.client.get(self.history_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 0)

    # ROADMAP PROGRESS TESTS

    def test_save_roadmap_progress(self):
        response = self.client.post(
            self.progress_url,
            {
                "job_id": 1,
                "completed_topics": [
                    "Python Basics",
                    "Django REST API"
                ]
            },
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        progress = RoadmapProgress.objects.get(
            user=self.user,
            job_id=1
        )

        self.assertEqual(
            progress.completed_topics,
            ["Python Basics", "Django REST API"]
        )

    def test_roadmap_progress_removes_duplicates(self):
        self.client.post(
            self.progress_url,
            {
                "job_id": 1,
                "completed_topics": ["Python", "Python", "Django"]
            },
            format="json"
        )

        progress = RoadmapProgress.objects.get(
            user=self.user,
            job_id=1
        )

        self.assertEqual(
            progress.completed_topics,
            ["Python", "Django"]
        )

    def test_get_roadmap_progress(self):
        RoadmapProgress.objects.create(
            user=self.user,
            job_id=1,
            completed_topics=["Python"]
        )

        response = self.client.get(
            self.progress_url,
            {"job_id": 1}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["completed_topics"], ["Python"])

    def test_roadmap_progress_user_isolation(self):
        RoadmapProgress.objects.create(
            user=self.other_user,
            job_id=1,
            completed_topics=["React"]
        )

        response = self.client.get(
            self.progress_url,
            {"job_id": 1}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["completed_topics"], [])

    def test_invalid_roadmap_progress(self):
        response = self.client.post(
            self.progress_url,
            {
                "job_id": -1,
                "completed_topics": []
            },
            format="json"
        )

        self.assertEqual(response.status_code, 400)

    def test_roadmap_progress_requires_authentication(self):
        self.client.credentials()

        response = self.client.get(
            self.progress_url,
            {"job_id": 1}
        )

        self.assertEqual(response.status_code, 401)