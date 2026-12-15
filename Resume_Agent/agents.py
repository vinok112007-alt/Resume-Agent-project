import os
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from crewai_tools import SerperDevTool

from tools import (
    read_resume_tool,
    scrape_website_tool,
    semantic_search_tool,
    github_profile_tool,
)

load_dotenv()

def run_resume_crew(resume_path, job_url, github_url, target_role, personal_details):
    groq_key = os.getenv("GROQ_API_KEY")
    serper_key = os.getenv("SERPER_API_KEY")

    if not groq_key:
        raise ValueError("GROQ_API_KEY is missing in .env")
    if not serper_key:
        raise ValueError("SERPER_API_KEY is missing in .env")

    os.environ["SERPER_API_KEY"] = serper_key

    llm = LLM(
        model="groq/openai/gpt-oss-20b",
        api_key=groq_key,
        temperature=0.2,
        max_tokens=1800,
    )

    search_tool = SerperDevTool()

    researcher = Agent(
        role="Profile Researcher",
        goal="Understand the candidate's actual experience and the target job requirements.",
        backstory=(
            "You are a careful career researcher. You verify information and never invent "
            "degrees, skills, employment, achievements, or project results."
        ),
        tools=[
            read_resume_tool, scrape_website_tool, github_profile_tool,
            semantic_search_tool, search_tool
        ],
        llm=llm,
        verbose=True,
        max_iter=4,
    )

    strategist = Agent(
        role="Resume Strategist",
        goal="Create an honest, ATS-friendly resume tailored to the target job.",
        backstory=(
            "You are an experienced resume strategist. You use evidence from the supplied "
            "resume and research. You never add unsupported claims."
        ),
        tools=[
            read_resume_tool, scrape_website_tool, semantic_search_tool, search_tool
        ],
        llm=llm,
        verbose=True,
        max_iter=3,
    )

    interviewer = Agent(
        role="Interview Preparator",
        goal="Prepare realistic interview questions and a focused preparation plan.",
        backstory=(
            "You are a technical interviewer and career coach. Questions must match the "
            "target role, job posting, and candidate's real projects and skills."
        ),
        tools=[
            read_resume_tool, scrape_website_tool, semantic_search_tool, search_tool
        ],
        llm=llm,
        verbose=True,
        max_iter=3,
    )

    research_task = Task(
        description=f"""
        Research this candidate and job.
        Resume file path: {resume_path}
        Job posting URL: {job_url}
        GitHub profile URL: {github_url}
        Target role: {target_role}
        Personal details supplied by candidate: {personal_details}

        Use the resume reader, job page scraper, GitHub profile tool and web search.
        Report verified candidate skills, projects, education, job requirements,
        relevant GitHub evidence, and any information you could not verify.
        Do not guess if a website blocks scraping.
        """,
        expected_output=(
            "A structured research report with candidate evidence, job requirements, "
            "GitHub findings, matching skills, gaps, and unverified information."
        ),
        agent=researcher,
    )

    resume_task = Task(
        description=f"""
        Create a tailored ATS-friendly resume for the target role: {target_role}.
        Candidate details: {personal_details}
        Use the research task findings and read the original resume.
        Include: professional summary, technical skills, education, projects,
        experience/internships if actually present, certifications if actually present.
        Prioritize job-relevant evidence. Keep it truthful. Do not invent metrics,
        dates, companies, qualifications, or skills. If information is missing,
        write [Please provide] rather than making it up.
        Return the resume in clean Markdown with clear headings.
        """,
        expected_output="A complete, concise, ATS-friendly tailored resume in Markdown.",
        agent=strategist,
        context=[research_task],
    )

    interview_task = Task(
        description=f"""
        Prepare interview material for the target role: {target_role}.
        Use the candidate's resume and the research report.
        Include:
        1. 10 role-specific technical questions with short answer guidance.
        2. 8 questions based on the candidate's own projects.
        3. 8 HR and behavioral questions with answer frameworks.
        4. 5 practical/coding or scenario questions where relevant.
        5. A 7-day preparation plan.
        Do not claim these are guaranteed questions from the employer.
        """,
        expected_output="A structured interview preparation guide with questions and answer guidance.",
        agent=interviewer,
        context=[research_task, resume_task],
    )

    crew = Crew(
        agents=[researcher, strategist, interviewer],
        tasks=[research_task, resume_task, interview_task],
        process=Process.sequential,
        verbose=True,
    )

    crew.kickoff()
    return {
        "research": research_task.output.raw if research_task.output else "No research output.",
        "resume": resume_task.output.raw if resume_task.output else "No resume output.",
        "interview": interview_task.output.raw if interview_task.output else "No interview output.",
    }
