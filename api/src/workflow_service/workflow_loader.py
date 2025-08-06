# workflow_loader.py (new file)
import yaml
import os

def load_workflow_definition(workflow_name: str) -> dict:
    base_path = os.path.join(os.path.dirname(__file__), "workflow_templates")
    file_path = os.path.join(base_path, f"{workflow_name}.yaml")

    with open(file_path, "r") as file:
        return yaml.safe_load(file)
