
from src.project_manager import (
    save_project,
    list_projects,
    load_project,
    delete_project,
    export_project
)


# Sample research papers
sample_papers = {
    "paper1.pdf": {
        "text": "Artificial Intelligence in Healthcare Research.",
        "pages": 5
    },
    "paper2.pdf": {
        "text": "Machine Learning in Medical Diagnosis.",
        "pages": 8
    }
}

# Sample reports
sample_reports = {
    "literature_review": "Sample literature review report.",
    "research_intelligence": "Sample research intelligence report."
}


# 1. Save project
result = save_project(
    "AI Healthcare Research",
    sample_papers,
    sample_reports
)

print("SAVE:", result)


# 2. List projects
projects = list_projects()

print("\nSAVED PROJECTS:")
print(projects)


# 3. Load project
project = load_project("ai_healthcare_research")

print("\nLOADED PROJECT:")
print(project["project_name"])
print("Papers:", len(project["papers"]))


# 4. Export project
zip_file = export_project("ai_healthcare_research")

print("\nEXPORT:", zip_file)


# 5. Delete project
result = delete_project("ai_healthcare_research")

print("\nDELETE:", result)
