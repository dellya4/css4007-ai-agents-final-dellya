import json
import os
import tempfile

from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

REGISTRY_PATH = (
    BASE_DIR / "data" / "experimental_projects.json"
)


class RegistryError(Exception):
    """Error while reading or updating the project registry."""


def _empty_registry():
    return {
        "version": 1,
        "projects": []
    }


def load_registry():
    """
    Load the local experimental project registry.

    Missing file means no registered projects.
    Invalid or corrupted data raises RegistryError.
    """

    if not REGISTRY_PATH.exists():
        return _empty_registry()

    try:
        with REGISTRY_PATH.open(
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)

    except (OSError, ValueError) as error:
        raise RegistryError(
            "Cannot read experimental project registry."
        ) from error

    if not isinstance(data, dict):
        raise RegistryError("Invalid registry format.")

    if data.get("version") != 1:
        raise RegistryError("Unsupported registry version.")

    projects = data.get("projects")

    if not isinstance(projects, list):
        raise RegistryError("Invalid registry projects.")

    seen_ids = set()

    for project in projects:

        if not isinstance(project, dict):
            raise RegistryError("Invalid registry entry.")

        required_fields = (
            "project_id",
            "name",
            "source_project_id",
            "created_by_agent",
            "recovery_allowed",
            "created_at"
        )

        if any(
            field not in project
            for field in required_fields
        ):
            raise RegistryError(
                "Registry entry has missing fields."
            )

        if any(
            not isinstance(project[field], str)
            or not project[field].strip()
            for field in (
                "project_id",
                "name",
                "source_project_id",
                "created_at"
            )
        ):
            raise RegistryError(
                "Registry entry contains invalid text fields."
            )

        if type(project["created_by_agent"]) is not bool:
            raise RegistryError("Invalid creator flag.")

        if type(project["recovery_allowed"]) is not bool:
            raise RegistryError("Invalid permission flag.")

        project_id = project["project_id"]

        if project_id in seen_ids:
            raise RegistryError(
                "Duplicate project ID in registry."
            )

        seen_ids.add(project_id)

    return data


def save_registry(data):
    """
    Save the registry using an atomic file replacement.

    The temporary file is created in the same
    directory as the registry.
    """

    REGISTRY_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=REGISTRY_PATH.parent,
            prefix=".registry-",
            suffix=".tmp",
            delete=False
        ) as file:

            temporary_path = Path(file.name)

            json.dump(
                data,
                file,
                indent=2,
                ensure_ascii=False
            )

            file.flush()
            os.fsync(file.fileno())

        os.replace(
            temporary_path,
            REGISTRY_PATH
        )

    except OSError as error:

        raise RegistryError(
            "Cannot save experimental project registry."
        ) from error

    finally:

        if (
            temporary_path is not None
            and temporary_path.exists()
        ):
            temporary_path.unlink()


def register_experimental_project(
    project_id,
    name,
    source_project_id,
    reference_project_id
):
    """
    Register a new experimental project.

    This function must only be called by trusted
    Python code after successful GNS3 duplication.
    """

    if not all(
        isinstance(value, str) and value.strip()
        for value in (
            project_id,
            name,
            source_project_id,
            reference_project_id
        )
    ):
        raise RegistryError("Invalid registration data.")

    if source_project_id != reference_project_id:
        raise RegistryError(
            "Only the reference project can be cloned."
        )

    if project_id == reference_project_id:
        raise RegistryError(
            "Reference project cannot be registered."
        )

    registry = load_registry()

    for project in registry["projects"]:

        if project["project_id"] == project_id:
            raise RegistryError(
                "Project is already registered."
            )

    entry = {
        "project_id": project_id,
        "name": name,
        "source_project_id": source_project_id,
        "created_by_agent": True,
        "recovery_allowed": True,
        "created_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    registry["projects"].append(entry)

    save_registry(registry)

    return entry


def is_registered_experimental_project(
    project_id,
    reference_project_id
):
    """
    Check whether a project is registered
    as an approved experimental copy.

    Invalid registry data fails closed.
    """

    if not isinstance(project_id, str):
        return False

    if project_id == reference_project_id:
        return False

    try:
        registry = load_registry()

    except RegistryError:
        return False

    for project in registry["projects"]:

        if (
            project["project_id"] == project_id
            and project["source_project_id"]
            == reference_project_id
            and project["created_by_agent"] is True
            and project["recovery_allowed"] is True
        ):
            return True

    return False


def revoke_experimental_project(project_id):
    """
    Revoke recovery permission for a registered project.

    This function is not exposed to the LLM.
    """

    registry = load_registry()

    for project in registry["projects"]:

        if project["project_id"] == project_id:

            project["recovery_allowed"] = False

            save_registry(registry)

            return True

    return False