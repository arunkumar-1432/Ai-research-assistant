
import json
import re
import shutil
import zipfile

from datetime import datetime
from pathlib import Path


# --------------------------------------------------
# PROJECT STORAGE CONFIGURATION
# --------------------------------------------------

PROJECTS_DIR = Path("research_projects")


# --------------------------------------------------
# DIRECTORY INITIALIZATION
# --------------------------------------------------

def initialize_projects_directory():
    """Create the project storage directory if needed."""

    PROJECTS_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# PROJECT NAME VALIDATION
# --------------------------------------------------

def create_project_id(project_name):
    """Convert a project name into a safe folder name."""

    name = project_name.strip().lower()

    name = re.sub(r"[^a-z0-9]+", "_", name)
    name = name.strip("_")

    if not name:
        raise ValueError("Please provide a valid project name.")

    return name


# --------------------------------------------------
# JSON SERIALIZATION
# --------------------------------------------------

def make_json_safe(value):
    """
    Convert common Python values into JSON-compatible values.
    """

    if value is None or isinstance(value, (str, int, float, bool)):
        return value

    if isinstance(value, Path):
        return str(value)

    if isinstance(value, dict):
        return {
            str(key): make_json_safe(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [make_json_safe(item) for item in value]

    return str(value)


# --------------------------------------------------
# SAVE RESEARCH PROJECT
# --------------------------------------------------

def save_project(project_name, papers, reports=None):
    """
    Save uploaded research papers and generated reports.

    papers:
        List or dictionary containing extracted paper data.

    reports:
        Dictionary containing generated AI reports.
    """

    initialize_projects_directory()

    project_id = create_project_id(project_name)

    project_path = PROJECTS_DIR / project_id

    project_path.mkdir(parents=True, exist_ok=True)

    project_data = {
        "project_id": project_id,
        "project_name": project_name.strip(),
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "papers": make_json_safe(papers),
        "reports": make_json_safe(reports or {})
    }

    project_file = project_path / "project.json"

    # Preserve the original creation date when updating.
    if project_file.exists():
        try:
            with open(project_file, "r", encoding="utf-8") as file:
                old_data = json.load(file)

            project_data["created_at"] = old_data.get(
                "created_at",
                project_data["created_at"]
            )

        except (json.JSONDecodeError, OSError):
            pass

    with open(project_file, "w", encoding="utf-8") as file:
        json.dump(
            project_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    return {
        "success": True,
        "project_id": project_id,
        "project_path": str(project_path),
        "message": "Research project saved successfully."
    }


# --------------------------------------------------
# LIST SAVED PROJECTS
# --------------------------------------------------

def list_projects():
    """Return metadata for all saved research projects."""

    initialize_projects_directory()

    projects = []

    for project_path in PROJECTS_DIR.iterdir():

        if not project_path.is_dir():
            continue

        project_file = project_path / "project.json"

        if not project_file.exists():
            continue

        try:
            with open(project_file, "r", encoding="utf-8") as file:
                data = json.load(file)

            papers = data.get("papers", [])

            paper_count = (
                len(papers)
                if isinstance(papers, (list, dict))
                else 0
            )

            projects.append({
                "project_id": data.get(
                    "project_id",
                    project_path.name
                ),
                "project_name": data.get(
                    "project_name",
                    project_path.name
                ),
                "created_at": data.get("created_at", ""),
                "updated_at": data.get("updated_at", ""),
                "paper_count": paper_count
            })

        except (json.JSONDecodeError, OSError):
            continue

    return sorted(
        projects,
        key=lambda project: project["updated_at"],
        reverse=True
    )


# --------------------------------------------------
# LOAD RESEARCH PROJECT
# --------------------------------------------------

def load_project(project_id):
    """Load a saved research project."""

    initialize_projects_directory()

    project_id = create_project_id(project_id)

    project_file = PROJECTS_DIR / project_id / "project.json"

    if not project_file.exists():
        raise FileNotFoundError(
            f"Project '{project_id}' was not found."
        )

    with open(project_file, "r", encoding="utf-8") as file:
        project_data = json.load(file)

    return project_data


# --------------------------------------------------
# DELETE RESEARCH PROJECT
# --------------------------------------------------

def delete_project(project_id):
    """Delete a saved research project and its folder."""

    initialize_projects_directory()

    project_id = create_project_id(project_id)

    project_path = PROJECTS_DIR / project_id

    if not project_path.exists():
        raise FileNotFoundError(
            f"Project '{project_id}' was not found."
        )

    if not project_path.is_dir():
        raise ValueError("Invalid project directory.")

    shutil.rmtree(project_path)

    return {
        "success": True,
        "message": "Research project deleted successfully."
    }


# --------------------------------------------------
# EXPORT RESEARCH PROJECT AS ZIP
# --------------------------------------------------

def export_project(project_id):
    """Create a ZIP archive of a saved research project."""

    initialize_projects_directory()

    project_id = create_project_id(project_id)

    project_path = PROJECTS_DIR / project_id

    if not project_path.exists():
        raise FileNotFoundError(
            f"Project '{project_id}' was not found."
        )

    zip_path = PROJECTS_DIR / f"{project_id}_export.zip"

    with zipfile.ZipFile(
        zip_path,
        "w",
        compression=zipfile.ZIP_DEFLATED
    ) as archive:

        for file_path in project_path.rglob("*"):

            if file_path.is_file():

                archive.write(
                    file_path,
                    arcname=str(
                        Path(project_id) / file_path.relative_to(project_path)
                    )
                )

    return zip_path
