import os
from pathlib import Path
from typing import Annotated, Callable, Literal, Mapping, Optional, Sequence

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, StringConstraints

from model_config import PROJECT_FOLDER, ModelConfigurationError, ask_model
from support_bot import answer_question, find_passage
from support_bot.knowledge import Passage


class QuestionRequest(BaseModel):
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)] = Field(
        examples=["How long is a table reservation?"]
    )
    project_id: Optional[str] = Field(default=None, examples=["board-game-cafe"])


class AnswerResponse(BaseModel):
    decision: Literal["answer", "handoff"]
    message: str
    source_file: Optional[str] = None
    source_section: Optional[str] = None


def create_app(
    projects: Mapping[str, Path],
    model: Callable[[str, str], dict],
    *,
    allowed_origins: Sequence[str] = (),
    default_project: Optional[str] = None,
) -> FastAPI:
    app = FastAPI(
        title="Support Chat API",
        description="Search project knowledge and get a source-grounded answer or a support handoff.",
        version="0.1.0",
    )
    if allowed_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=allowed_origins,
            allow_methods=["POST"],
            allow_headers=["Content-Type"],
        )

    if default_project is None and len(projects) == 1:
        default_project = next(iter(projects))

    def knowledge_folder(project_id: Optional[str]) -> Path:
        if project_id is None:
            if default_project is None:
                raise HTTPException(status_code=422, detail="Select a project. See GET /projects.")
            project_id = default_project
        if project_id not in projects:
            raise HTTPException(status_code=404, detail="Unknown project. See GET /projects.")
        return projects[project_id]

    @app.get("/index.html", response_class=FileResponse, include_in_schema=False)
    def chat_screen() -> FileResponse:
        return FileResponse(PROJECT_FOLDER / "index.html", media_type="text/html")

    @app.get("/", response_class=FileResponse, include_in_schema=False)
    @app.get("/chat.html", response_class=FileResponse, include_in_schema=False)
    def game_demo() -> FileResponse:
        return FileResponse(PROJECT_FOLDER / "chat.html", media_type="text/html")

    @app.get("/projects")
    def list_projects() -> list[str]:
        """List the project IDs you can use with search and answer."""
        return sorted(projects)

    @app.post("/search")
    def search(request: QuestionRequest) -> Optional[Passage]:
        """Preview the matching section without making an OpenAI call."""
        return find_passage(request.question, knowledge_folder(request.project_id))

    @app.post("/answer", response_model=AnswerResponse, response_model_exclude_none=True)
    def answer(request: QuestionRequest) -> dict:
        """Get a greeting, acknowledgment, answer from the knowledge base, or handoff reason."""
        folder = knowledge_folder(request.project_id)
        try:
            return answer_question(request.question, folder, model)
        except ModelConfigurationError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    return app


def load_projects(directory: Path) -> dict[str, Path]:
    """Load project IDs from folders containing a knowledge directory."""
    projects = {
        project.name: project / "knowledge"
        for project in directory.iterdir()
        if (project / "knowledge").is_dir()
    }
    if not projects:
        raise ValueError(f"No project knowledge folders found in {directory}")
    return projects


projects_directory = os.getenv("SUPPORT_CHAT_PROJECTS_DIR")
app = create_app(
    load_projects(Path(projects_directory).expanduser() if projects_directory else PROJECT_FOLDER / "examples"),
    ask_model,
    default_project=None if projects_directory else "least-count-rush",
    allowed_origins=tuple(
        origin.strip()
        for origin in os.getenv("SUPPORT_CHAT_ALLOWED_ORIGINS", "").split(",")
        if origin.strip()
    ),
)
