from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework.authtoken.models import Token

from resumes.models import Resume, ResumeAnalysis
from .models import Job, JobMatchHistory
from .views import normalize_skill, calculate_job_match


class JobMatchingLogicTests(APITestCase):

    def setUp(self):
        self.job = Job.objects.create(
            title="Python Full Stack Developer",
            company="Test Company",
            description="Python Django React developer",
            required_skills=[
                "Python", "Django", "React.js", "MySQL"
            ],
            location="Coimbatore",
            job_type="Full Time",
            experience="Fresher",
        )

    def test_normalize_skill_aliases(self):
        self.assertEqual(normalize_skill("React"), "react.js")
        self.assertEqual(normalize_skill("ReactJS"), "react.js")
        self.assertEqual(normalize_skill("JS"), "javascript")
        self.assertEqual(normalize_skill("NodeJS"), "node.js")
        self.assertEqual(normalize_skill("RESTful API"), "rest api")

    def test_normalize_skill_invalid_input(self):
        self.assertEqual(normalize_skill(123), "")
        self.assertEqual(normalize_skill(None), "")

    def test_calculate_job_match(self):
        result = calculate_job_match(
            self.job,
            {"python", "django"}
        )

        self.assertEqual(result["match_score"], 50.0)
        self.assertEqual(result["total_matched_skills"], 2)
        self.assertEqual(result["total_missing_skills"], 2)
        self.assertEqual(
            result["matched_skills"],
            ["Python", "Django"]
        )

    def test_calculate_job_match_with_aliases(self):
        result = calculate_job_match(
            self.job,
            {"python", "django", "react.js", "mysql"}
        )

        self.assertEqual(result["match_score"], 100.0)

    def test_calculate_job_match_with_no_required_skills(self):
        self.job.required_skills = []
        self.job.save()

        result = calculate_job_match(self.job, {"python"})

        self.assertEqual(result["match_score"], 0.0)
        self.assertEqual(result["total_required_skills"], 0)


class JobAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="jobuser",
            password="TestPass123!"
        )
        self.token = Token.objects.create(user=self.user)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {self.token.key}"
        )

        self.job = Job.objects.create(
            title="Python Developer",
            company="ABC Tech",
            description="Python Django development",
            required_skills=["Python", "Django", "React.js"],
            location="Coimbatore",
            job_type="Full Time",
            experience="Fresher",
        )

    def create_resume(self, user=None, skills=None, create_analysis=True):
        user = user or self.user

        resume = Resume.objects.create(
            user=user,
            file="resumes/test_resume.pdf"
        )

        if create_analysis:
            ResumeAnalysis.objects.create(
                resume=resume,
                skills=skills or ["Python", "Django"]
            )

        return resume

    def test_job_list_requires_authentication(self):
        self.client.credentials()

        response = self.client.get("/api/jobs/")

        self.assertEqual(response.status_code, 401)

    def test_job_list_without_resume(self):
        response = self.client.get("/api/jobs/")

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            any(item["id"] == self.job.id for item in response.data)
        )

    def test_job_list_with_resume_match_score(self):
        self.create_resume(skills=["Python", "Django"])

        response = self.client.get("/api/jobs/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["match_score"], 66.67)

    def test_job_list_ranks_best_match_first(self):
        self.create_resume(
            skills=["Python", "Django"]
        )

        better_job = Job.objects.create(
            title="Full Stack Developer",
            company="XYZ Tech",
            description="Python Django React MySQL",
            required_skills=["Python", "Django"],
            location="Coimbatore",
            job_type="Full Time",
            experience="Fresher",
        )

        response = self.client.get("/api/jobs/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["id"], better_job.id)

    def test_match_job_success(self):
        resume = self.create_resume(skills=["Python", "Django"])

        response = self.client.post(
            f"/api/jobs/{self.job.id}/match/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["resume_id"], resume.id)
        self.assertEqual(response.data["match_score"], 66.67)
        self.assertEqual(JobMatchHistory.objects.count(), 1)

    def test_match_job_without_resume(self):
        response = self.client.post(
            f"/api/jobs/{self.job.id}/match/"
        )

        self.assertEqual(response.status_code, 400)

    def test_match_job_without_analysis(self):
        self.create_resume(create_analysis=False)

        response = self.client.post(
            f"/api/jobs/{self.job.id}/match/"
        )

        self.assertEqual(response.status_code, 404)

    def test_match_nonexistent_job(self):
        response = self.client.post("/api/jobs/99999/match/")

        self.assertEqual(response.status_code, 404)

    def test_skill_gap_analysis_success(self):
        self.create_resume(skills=["Python"])

        response = self.client.get(
            f"/api/jobs/{self.job.id}/skill-gap/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["matched_skills"], ["Python"])
        self.assertEqual(
            response.data["missing_skills"],
            ["Django", "React.js"]
        )

    def test_skill_gap_without_resume(self):
        response = self.client.get(
            f"/api/jobs/{self.job.id}/skill-gap/"
        )

        self.assertEqual(response.status_code, 400)

    def test_match_history_user_isolation(self):
        resume = self.create_resume()

        JobMatchHistory.objects.create(
            user=self.user,
            job=self.job,
            resume=resume,
            match_score=66.67,
            matched_skills=["Python", "Django"],
            missing_skills=["React.js"],
        )

        other_user = User.objects.create_user(
            username="anotheruser",
            password="TestPass123!"
        )

        other_resume = self.create_resume(
            user=other_user,
            skills=["Python"]
        )

        JobMatchHistory.objects.create(
            user=other_user,
            job=self.job,
            resume=other_resume,
            match_score=33.33,
        )

        response = self.client.get("/api/jobs/match-history/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

    def test_delete_own_match_history(self):
        resume = self.create_resume()

        history = JobMatchHistory.objects.create(
            user=self.user,
            job=self.job,
            resume=resume,
            match_score=50,
        )

        response = self.client.delete(
            f"/api/jobs/match-history/{history.id}/delete/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            JobMatchHistory.objects.filter(id=history.id).exists()
        )

    def test_cannot_delete_other_users_history(self):
        other_user = User.objects.create_user(
            username="otheruser",
            password="TestPass123!"
        )

        other_resume = self.create_resume(user=other_user)

        history = JobMatchHistory.objects.create(
            user=other_user,
            job=self.job,
            resume=other_resume,
            match_score=50,
        )

        response = self.client.delete(
            f"/api/jobs/match-history/{history.id}/delete/"
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(
            JobMatchHistory.objects.filter(id=history.id).exists()
        )

    def test_match_history_requires_authentication(self):
        self.client.credentials()

        response = self.client.get("/api/jobs/match-history/")

        self.assertEqual(response.status_code, 401)