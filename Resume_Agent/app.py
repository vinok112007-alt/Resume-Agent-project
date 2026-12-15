
import os
import tempfile
import streamlit as st
from dotenv import load_dotenv

# Load API keys
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="AI Resume & Interview Agent",
    page_icon="📄",
    layout="wide"
)

# Main heading
st.title("📄 AI Resume & Interview Preparation Agent")

st.markdown("""
Upload your existing resume, enter your job details and GitHub profile.
Our AI agents will analyze your profile and prepare a job-specific resume
and interview preparation guide.
""")

st.divider()

# Candidate form
with st.form("candidate_form"):

    st.header("👤 Candidate Information")

    col1, col2 = st.columns(2)

    with col1:
        resume_file = st.file_uploader(
            "Upload Your Resume (PDF / DOCX)",
            type=["pdf", "docx"]
        )

        photo_file = st.file_uploader(
            "Upload Profile Photo (Optional)",
            type=["png", "jpg", "jpeg"]
        )

        full_name = st.text_input("Full Name")
        email = st.text_input("Email")
        phone = st.text_input("Phone Number")
        location = st.text_input("Location")

    with col2:
        target_role = st.text_input(
            "Target Job Role",
            placeholder="Example: Full Stack Developer"
        )

        job_url = st.text_input(
            "Job Posting URL",
            placeholder="Paste job posting URL"
        )

        github_url = st.text_input(
            "GitHub Profile URL",
            placeholder="https://github.com/username"
        )

        linkedin_url = st.text_input(
            "LinkedIn Profile URL (Optional)"
        )

    st.subheader("Additional Information")

    extra_details = st.text_area(
        "Skills, Education, Projects and Achievements",
        placeholder="Enter any additional details..."
    )

    submitted = st.form_submit_button(
        "🚀 Generate Resume & Interview Preparation",
        type="primary",
        use_container_width=True
    )


# Execute agents after button click
if submitted:

    if not resume_file:
        st.error("Please upload your resume.")

    elif not target_role or not job_url or not github_url:
        st.error("Please enter Job Role, Job Posting URL and GitHub URL.")

    elif not os.getenv("GROQ_API_KEY"):
        st.error("GROQ_API_KEY is missing in your .env file.")

    elif not os.getenv("SERPER_API_KEY"):
        st.error("SERPER_API_KEY is missing in your .env file.")

    else:

        resume_path = None

        try:
            # Import heavy modules only when required
            from agents import run_resume_crew
            from resume_builder import create_docx

            # Save uploaded resume temporarily
            suffix = (
                ".pdf"
                if resume_file.name.lower().endswith(".pdf")
                else ".docx"
            )

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=suffix
            ) as temp:

                temp.write(resume_file.getvalue())
                resume_path = temp.name

            # Prepare candidate details
            personal_details = f"""
            Full Name: {full_name}
            Email: {email}
            Phone: {phone}
            Location: {location}
            LinkedIn: {linkedin_url}
            Additional Details: {extra_details}
            """

            # Display progress
            st.divider()
            st.header("🤖 AI Agents Working")

            progress = st.status(
                "Starting AI Resume Agents...",
                expanded=True
            )

            progress.write("🔍 Profile Researcher is analyzing your profile.")
            progress.write("📝 Resume Strategist is preparing your resume.")
            progress.write("🎯 Interview Preparator is generating questions.")

            with st.spinner(
                "AI agents are working. Please wait..."
            ):

                outputs = run_resume_crew(
                    resume_path=resume_path,
                    job_url=job_url,
                    github_url=github_url,
                    target_role=target_role,
                    personal_details=personal_details
                )

            progress.update(
                label="AI analysis completed!",
                state="complete",
                expanded=False
            )

            st.success("Your Resume and Interview Preparation are ready!")

            # Display results
            st.divider()
            st.header("📊 Your AI Generated Results")

            tab1, tab2, tab3 = st.tabs([
                "📄 Tailored Resume",
                "🔍 Research Report",
                "🎯 Interview Preparation"
            ])

            # Resume tab
            with tab1:

                st.subheader("Job-Specific Resume")

                st.markdown(outputs["resume"])

                docx_bytes = create_docx(outputs["resume"])

                st.download_button(
                    label="⬇️ Download Resume (DOCX)",
                    data=docx_bytes,
                    file_name="AI_Tailored_Resume.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True
                )

            # Research tab
            with tab2:

                st.subheader("Candidate Profile Analysis")

                st.markdown(outputs["research"])

            # Interview tab
            with tab3:

                st.subheader("Interview Preparation Guide")

                st.markdown(outputs["interview"])

                st.download_button(
                    label="⬇️ Download Interview Guide",
                    data=outputs["interview"],
                    file_name="Interview_Preparation.txt",
                    mime="text/plain",
                    use_container_width=True
                )

        except Exception as e:

            st.error("Something went wrong while generating your results.")

            st.exception(e)

        finally:

            if resume_path and os.path.exists(resume_path):
                os.remove(resume_path)


# Footer
st.divider()

st.markdown("""
<div style="text-align:center; color:gray;">
    AI Resume & Interview Preparation Agent<br>
    Powered by CrewAI + Groq + Serper
</div>
""", unsafe_allow_html=True)
