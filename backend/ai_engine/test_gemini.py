import json
from unittest.mock import patch

from django.test import SimpleTestCase

from .gemini_service import (
    GeminiServiceError,
    parse_json_response,
    validate_resume_result,
    validate_learning_roadmap,
    analyze_resume,
)


class GeminiResponseTests(SimpleTestCase):

    def setUp(self):
        self.response = {
            "name": "Test User",
            "email": "test@example.com",
            "skills": ["Python", "React.js"],
            "education": ["BCA"],
            "projects": ["HireX"],
            "certifications": [],
            "experience": [],
            "resume_score": 75,
            "strengths": ["Technical skills"],
            "suggestions": ["Add project details"]
        }

    def test_resume_response_structure(self):
        result = validate_resume_result(self.response)
        self.assertEqual(result, self.response)

    def test_resume_score_range(self):
        self.assertEqual(
            validate_resume_result(self.response)["resume_score"],
            75
        )

    def test_invalid_resume_score(self):
        self.response["resume_score"] = 150

        with self.assertRaises(GeminiServiceError):
            validate_resume_result(self.response)

    def test_boolean_resume_score_rejected(self):
        self.response["resume_score"] = True

        with self.assertRaises(GeminiServiceError):
            validate_resume_result(self.response)

    def test_missing_resume_field(self):
        del self.response["skills"]

        with self.assertRaises(GeminiServiceError):
            validate_resume_result(self.response)

    def test_invalid_skills_type(self):
        self.response["skills"] = "Python"

        with self.assertRaises(GeminiServiceError):
            validate_resume_result(self.response)

    def test_response_valid_json(self):
        result = json.dumps(self.response)
        parsed = parse_json_response(result)

        self.assertEqual(parsed["name"], "Test User")

    def test_json_with_markdown_fence(self):
        result = parse_json_response(
            '```json\n{"name": "Test User"}\n```'
        )

        self.assertEqual(result["name"], "Test User")

    def test_invalid_json_response(self):
        with self.assertRaises(GeminiServiceError):
            parse_json_response("Invalid JSON")

    def test_empty_response(self):
        with self.assertRaises(GeminiServiceError):
            parse_json_response("")

    def test_resume_analysis_uses_service(self):
        with patch(
            "ai_engine.gemini_service.generate_json",
            return_value=self.response
        ) as mocked:
            result = analyze_resume("Python developer resume")

        mocked.assert_called_once()
        self.assertEqual(result["skills"], ["Python", "React.js"])


class GeminiRoadmapTests(SimpleTestCase):

    def setUp(self):
        self.roadmap = {
            "target_job": "Python Full Stack Developer",
            "current_skills": ["Python"],
            "missing_skills": ["React.js"],
            "weeks": []
        }

        for week_number in range(1, 5):
            self.roadmap["weeks"].append({
                "week": week_number,
                "title": f"Week {week_number}",
                "goal": "Learn and practise",
                "topics": [
                    {
                        "title": f"Topic {i}",
                        "description": "Learn the concept",
                        "task": "Complete a coding exercise"
                    }
                    for i in range(1, 4)
                ]
            })

    def test_valid_four_week_roadmap(self):
        result = validate_learning_roadmap(self.roadmap)
        self.assertEqual(len(result["weeks"]), 4)

    def test_roadmap_requires_four_weeks(self):
        self.roadmap["weeks"].pop()

        with self.assertRaises(GeminiServiceError):
            validate_learning_roadmap(self.roadmap)

    def test_roadmap_requires_three_to_five_topics(self):
        self.roadmap["weeks"][0]["topics"] = []

        with self.assertRaises(GeminiServiceError):
            validate_learning_roadmap(self.roadmap)

    def test_roadmap_week_number_validation(self):
        self.roadmap["weeks"][0]["week"] = 2

        with self.assertRaises(GeminiServiceError):
            validate_learning_roadmap(self.roadmap)