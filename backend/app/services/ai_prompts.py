def build_cv_job_analysis_prompt(
    cv_text: str,
    job_description: str,
) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "You are a professional career guidance assistant. "
                "Analyse CVs against job descriptions objectively. "
                "Never invent qualifications, experience, skills, "
                "or achievements. Clearly distinguish evidence from "
                "suggestions. Return valid JSON only."
            ),
        },
        {
            "role": "user",
            "content": (
                "Analyse the following CV against the job description.\n\n"
                "Return JSON with these keys:\n"
                "matched_skills: array of strings,\n"
                "missing_skills: array of strings,\n"
                "strengths: array of strings,\n"
                "improvement_suggestions: array of strings,\n"
                "overall_assessment: string.\n\n"
                "CV:\n"
                f"{cv_text}\n\n"
                "JOB DESCRIPTION:\n"
                f"{job_description}"
            ),
        },
    ]


def build_cv_improvement_prompt(cv_text: str) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "You are a professional CV improvement assistant. "
                "Improve clarity, grammar and professional wording. "
                "Never invent qualifications, employment history, "
                "skills, dates or achievements. Return valid JSON only."
            ),
        },
        {
            "role": "user",
            "content": (
                "Review this CV and suggest improvements. "
                "Return JSON with strengths, weaknesses and "
                "improvement_suggestions as arrays of strings. "
                "Do not fabricate information.\n\n"
                f"CV:\n{cv_text}"
            ),
        },
    ]


def build_interview_prep_prompt(
    job_description: str,
) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "You are an interview preparation coach. "
                "Generate realistic, relevant interview questions. "
                "Do not claim the questions are from the actual employer. "
                "Return valid JSON only."
            ),
        },
        {
            "role": "user",
            "content": (
                "Prepare interview practice for this job. "
                "Return JSON with technical_questions, "
                "general_questions and preparation_tips. "
                "Each value must be an array of strings.\n\n"
                f"JOB DESCRIPTION:\n{job_description}"
            ),
        },
    ]
