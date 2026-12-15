import requests
from bs4 import BeautifulSoup
from crewai.tools import tool
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from document_reader import read_resume_file

@tool("Read Resume Tool")
def read_resume_tool(file_path: str) -> str:
    """Read and return the text content from a PDF or DOCX resume file path."""
    try:
        return read_resume_file(file_path)
    except Exception as exc:
        return f"Resume reading error: {exc}"

@tool("Website Scraper Tool")
def scrape_website_tool(url: str) -> str:
    """Extract readable text from a public job posting or public profile webpage URL."""
    try:
        response = requests.get(
            url,
            timeout=20,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        text = " ".join(soup.get_text(" ").split())
        return text[:12000] if text else "No readable page text found."
    except Exception as exc:
        return f"Website scraping failed: {exc}. The site may block automated access."

@tool("Semantic Search Tool")
def semantic_search_tool(query: str, content: str) -> str:
    """Find the most relevant sentences in supplied resume or job text using sentence embeddings."""
    try:
        model = SentenceTransformer("all-MiniLM-L6-v2")
        chunks = [s.strip() for s in content.replace("\\n", ". ").split(".") if len(s.strip()) > 20]
        if not chunks:
            return "No useful text chunks found."
        embeddings = model.encode([query] + chunks)
        scores = cosine_similarity([embeddings[0]], embeddings[1:])[0]
        ranked = sorted(zip(scores, chunks), reverse=True)[:6]
        return "\\n".join(f"- {chunk}" for score, chunk in ranked if score > 0.15)
    except Exception as exc:
        return f"Semantic search could not run: {exc}"

@tool("GitHub Profile Research Tool")
def github_profile_tool(github_url: str) -> str:
    """Read public GitHub profile details and public repositories from a GitHub profile URL."""
    try:
        username = github_url.rstrip("/").split("/")[-1]
        if not username or username.lower() in {"", "github.com"}:
            return "Invalid GitHub profile URL."
        headers = {"Accept": "application/vnd.github+json"}
        user_response = requests.get(
            f"https://api.github.com/users/{username}", headers=headers, timeout=15
        )
        user_response.raise_for_status()
        user = user_response.json()
        repos_response = requests.get(
            f"https://api.github.com/users/{username}/repos?sort=updated&per_page=20",
            headers=headers, timeout=15
        )
        repos_response.raise_for_status()
        repos = repos_response.json()

        repo_lines = []
        for repo in repos:
            repo_lines.append(
                f"- {repo.get('name')}: {repo.get('description') or 'No description'} "
                f"| Language: {repo.get('language') or 'Not specified'} "
                f"| Stars: {repo.get('stargazers_count', 0)} "
                f"| URL: {repo.get('html_url')}"
            )

        return (
            f"Name: {user.get('name') or 'Not provided'}\\n"
            f"Bio: {user.get('bio') or 'Not provided'}\\n"
            f"Public repositories: {user.get('public_repos', 0)}\\n"
            f"Profile: {user.get('html_url')}\\n"
            + "\\n".join(repo_lines)
        )
    except Exception as exc:
        return f"GitHub research failed: {exc}. Check the public profile URL or API rate limit."
