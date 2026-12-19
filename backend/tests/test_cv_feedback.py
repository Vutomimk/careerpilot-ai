from app.services.cv_feedback import sanitize_cv_feedback

CV_TEXT = """
PROFESSIONAL PROFILE
Full-stack developer with React and ASP.NET Core experience.

PROJECTS
Inventory Management System

TECHNICAL SKILLS
Python, C#, React, SQL

EDUCATION
National Diploma in Computer Systems Engineering

PROFESSIONAL EXPERIENCE
Junior Software Developer
"""


def test_removes_recommendation_to_add_existing_profile():
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": ["Add a professional profile to your CV."],
        },
        CV_TEXT,
    )

    assert result["improvement_suggestions"] == []


def test_removes_recommendation_to_add_existing_education_section():
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": ["Create an education section."],
        },
        CV_TEXT,
    )

    assert result["improvement_suggestions"] == []


def test_removes_recommendation_to_add_existing_projects_section():
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": ["Include a projects section."],
        },
        CV_TEXT,
    )

    assert result["improvement_suggestions"] == []


def test_removes_recommendation_to_add_existing_skills_section():
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": ["Add a technical skills section."],
        },
        CV_TEXT,
    )

    assert result["improvement_suggestions"] == []


def test_keeps_suggestions_to_improve_existing_sections():
    suggestions = [
        "Make your professional profile more detailed.",
        "Quantify achievements in your professional experience.",
        "Explain the challenges addressed in your projects.",
        "Include specific examples of how you used technical skills.",
    ]

    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": suggestions,
        },
        CV_TEXT,
    )

    assert result["improvement_suggestions"] == suggestions


def test_removes_corrupted_multilingual_feedback():
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [
                "Use specific examples of your work.",
                "çç»ä½¿C#ãTypeScriptãJavaScriptç­å¤ç§ programming è¯­è¨",
            ],
        },
        CV_TEXT,
    )

    assert result["improvement_suggestions"] == ["Use specific examples of your work."]


def test_keeps_empty_weaknesses():
    result = sanitize_cv_feedback(
        {
            "strengths": ["Strong technical skills."],
            "weaknesses": [],
            "improvement_suggestions": [],
        },
        CV_TEXT,
    )

    assert result["weaknesses"] == []


def test_does_not_remove_section_advice_when_section_is_missing():
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": ["Add a professional profile to your CV."],
        },
        "EDUCATION\nNational Diploma\n",
    )

    assert len(result["improvement_suggestions"]) == 1


def test_preserves_original_analysis():
    original = {
        "strengths": ["Strong technical skills."],
        "weaknesses": [],
        "improvement_suggestions": ["Quantify your achievements."],
    }

    sanitize_cv_feedback(original, CV_TEXT)

    assert original["strengths"] == ["Strong technical skills."]


def test_decodes_html_entities_in_feedback():
    result = sanitize_cv_feedback(
        {
            "strengths": ["**?**&#x53;trong technical skills."],
            "weaknesses": [],
            "improvement_suggestions": [],
        },
        CV_TEXT,
    )

    assert result["strengths"] == ["Strong technical skills."]


def test_removes_model_bullet_prefix():
    result = sanitize_cv_feedback(
        {
            "strengths": ["**?** Strong technical skills."],
            "weaknesses": [],
            "improvement_suggestions": [],
        },
        CV_TEXT,
    )

    assert result["strengths"] == ["Strong technical skills."]


def test_removes_hypothetical_percentage_examples():
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [
                "Add results, for example 30% faster processing."
            ],
        },
        CV_TEXT,
    )

    assert result["improvement_suggestions"] == []


def test_removes_generic_replacement_advice_for_existing_profile():
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [
                "Consider adding a more detailed summary rather than "
                "a professional profile that is somewhat generic."
            ],
        },
        CV_TEXT,
    )

    assert result["improvement_suggestions"] == []


def test_removes_generic_education_detail_advice():
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [
                "Provide more detailed information about your education."
            ],
        },
        CV_TEXT,
    )

    assert result["improvement_suggestions"] == []


def test_removes_optional_linkedin_advice():
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [
                "Add a LinkedIn profile to strengthen your CV."
            ],
        },
        CV_TEXT,
    )

    assert result["improvement_suggestions"] == []


def test_keeps_specific_project_improvement_advice():
    suggestion = (
        "In the Inventory Management System project, explain how "
        "the stock adjustment feature works and what problem it solves."
    )

    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [suggestion],
        },
        CV_TEXT,
    )

    assert result["improvement_suggestions"] == [suggestion]


CV_WITH_PROJECT_LINKS = (
    CV_TEXT
    + """
Live project: https://careerpilot.example.com
GitHub repository: https://github.com/example/inventory-management
"""
)

CV_WITH_PROJECT_TECHNOLOGIES = (
    CV_TEXT
    + """
Inventory Management System
React and TypeScript frontend with an ASP.NET Core REST API
and SQL Server. Includes JWT authentication and Excel bulk import.
"""
)


def test_removes_request_for_live_project_link_when_cv_already_has_one():
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [
                "Add a live project link to the Inventory Management System."
            ],
        },
        CV_WITH_PROJECT_LINKS,
    )

    assert result["improvement_suggestions"] == []


def test_removes_request_for_github_link_when_cv_already_has_one():
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [
                "Include a GitHub repository link for your project."
            ],
        },
        CV_WITH_PROJECT_LINKS,
    )

    assert result["improvement_suggestions"] == []


def test_keeps_project_description_improvement_when_links_exist():
    suggestion = (
        "Explain how the stock adjustment feature works and what problem it solves."
    )

    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [suggestion],
        },
        CV_WITH_PROJECT_LINKS,
    )

    assert result["improvement_suggestions"] == [suggestion]


def test_removes_request_to_relist_existing_project_technologies():
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [
                "Clarify the technologies used in the "
                "Inventory Management System project."
            ],
        },
        CV_WITH_PROJECT_TECHNOLOGIES,
    )

    assert result["improvement_suggestions"] == []


def test_keeps_project_business_purpose_improvement():
    suggestion = (
        "Explain the business problem that the Inventory "
        "Management System solves for its users."
    )

    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [suggestion],
        },
        CV_WITH_PROJECT_TECHNOLOGIES,
    )

    assert result["improvement_suggestions"] == [suggestion]


def test_removes_unsupported_specific_metrics_examples():
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [
                "Consider adding more specific metrics or achievements, "
                "such as the number of applications developed or the "
                "percentage of time spent on testing."
            ],
        },
        CV_WITH_PROJECT_LINKS,
    )

    assert result["improvement_suggestions"] == []


def test_removes_generic_technology_version_advice():
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [
                "In the Technical Skills section, consider adding "
                "specific technology versions, such as ASP.NET Core "
                "3.1 or React 17.0.2."
            ],
        },
        CV_WITH_PROJECT_TECHNOLOGIES,
    )

    assert result["improvement_suggestions"] == []


def test_removes_link_to_live_website_when_cv_already_has_links():
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [
                "Consider adding a link to the live website of "
                "the Inventory Management System."
            ],
        },
        CV_WITH_PROJECT_LINKS,
    )

    assert result["improvement_suggestions"] == []


def test_removes_github_link_request_when_cv_already_has_links():
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [
                "Consider adding a link to the GitHub repository "
                "of the PHP Web Applications project."
            ],
        },
        CV_WITH_PROJECT_LINKS,
    )

    assert result["improvement_suggestions"] == []


def test_keeps_project_context_and_business_value_advice():
    suggestion = (
        "Add more context about the challenges and benefits "
        "of the Inventory Management System."
    )

    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [suggestion],
        },
        CV_WITH_PROJECT_TECHNOLOGIES,
    )

    assert result["improvement_suggestions"] == [suggestion]


def test_removes_request_for_summary_when_professional_profile_exists():
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [
                "Consider adding a clear and concise summary of your "
                "experience and skills in the Professional Profile section."
            ],
        },
        CV_TEXT,
    )

    assert result["improvement_suggestions"] == []


def test_keeps_profile_summary_advice_when_profile_is_missing():
    suggestion = "Add a professional summary to explain your experience."

    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [suggestion],
        },
        "EDUCATION\\nNational Diploma\\n",
    )

    assert result["improvement_suggestions"] == [suggestion]


def test_removes_skills_grouping_advice_when_skills_are_already_categorised():
    cv_text = (
        CV_TEXT
        + """
Languages: C#, TypeScript, Python
Frontend: React, Tailwind CSS
Backend: FastAPI, ASP.NET Core
Data: PostgreSQL, SQL Server
"""
    )
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [
                "In the Technical Skills section, consider grouping "
                "similar skills together to improve readability."
            ],
        },
        cv_text,
    )

    assert result["improvement_suggestions"] == []


def test_keeps_skills_grouping_advice_when_skills_are_not_categorised():
    suggestion = "Group similar skills together to improve readability."

    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [suggestion],
        },
        CV_TEXT,
    )

    assert result["improvement_suggestions"] == [suggestion]


def test_removes_pgce_context_advice_when_course_and_specialisation_are_listed():
    cv_text = (
        CV_TEXT
        + """
PGCE ? ICT
UNISA | 2026 ? 2027. CAT (FET) & Technology (Senior Phase)
"""
    )
    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [
                "In the Education section, consider adding a brief "
                "description of your PGCE ? ICT course at UNISA to "
                "provide more context about your ICT education."
            ],
        },
        cv_text,
    )

    assert result["improvement_suggestions"] == []


def test_keeps_pgce_context_advice_when_specialisation_is_missing():
    cv_text = "EDUCATION\\nPGCE ? ICT\\nUNISA | 2026 ? 2027\\n"
    suggestion = (
        "Add a brief description of your PGCE course to explain the specialisation."
    )

    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [suggestion],
        },
        cv_text,
    )

    assert result["improvement_suggestions"] == [suggestion]


def test_keeps_project_problem_and_challenge_advice():
    suggestion = (
        "In the Projects section, add a brief description of the problem "
        "you were trying to solve or the challenge you overcame."
    )

    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [suggestion],
        },
        CV_TEXT,
    )

    assert result["improvement_suggestions"] == [suggestion]


def test_removes_pgce_graduation_date_advice_when_date_is_already_listed():
    cv_text = """
    EDUCATION
    PGCE ? ICT
    UNISA | 2026 ? 2027
    CAT (FET) & Technology (Senior Phase)
    """
    suggestion = (
        "Update the Education section to include the expected "
        "graduation date for the PGCE ? ICT course."
    )

    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [suggestion],
        },
        cv_text,
    )

    assert result["improvement_suggestions"] == []


def test_keeps_graduation_date_advice_when_date_is_missing():
    cv_text = """
    EDUCATION
    PGCE ? ICT
    UNISA
    """
    suggestion = "Include the expected graduation date for the PGCE course."

    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [suggestion],
        },
        cv_text,
    )

    assert result["improvement_suggestions"] == [suggestion]


def test_removes_generic_soft_skills_section_advice_when_experience_demonstrates_them():
    cv_text = """
    PROFESSIONAL EXPERIENCE
    Part-time Tutor
    Tutored undergraduates in programming and ICT applications.

    Electrician
    Led electrical projects and supervised a team.
    """
    suggestion = (
        "Consider adding a section for soft skills, such as "
        "communication, teamwork, or problem-solving."
    )

    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [suggestion],
        },
        cv_text,
    )

    assert result["improvement_suggestions"] == []


def test_keeps_soft_skills_advice_when_cv_has_no_supporting_evidence():
    cv_text = """
    EDUCATION
    National Diploma in Computer Systems Engineering.
    """
    suggestion = (
        "Consider adding a section for soft skills, such as communication and teamwork."
    )

    result = sanitize_cv_feedback(
        {
            "strengths": [],
            "weaknesses": [],
            "improvement_suggestions": [suggestion],
        },
        cv_text,
    )

    assert result["improvement_suggestions"] == [suggestion]
