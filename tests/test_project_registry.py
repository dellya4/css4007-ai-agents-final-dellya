import pytest

from GNS import project_registry


REFERENCE_ID = "reference-001"
COPY_ID = "copy-001"


@pytest.fixture
def isolated_registry(tmp_path, monkeypatch):

    registry_file = (
        tmp_path / "experimental_projects.json"
    )

    monkeypatch.setattr(
        project_registry,
        "REGISTRY_PATH",
        registry_file
    )

    return registry_file


def register_copy():

    return project_registry.register_experimental_project(
        project_id=COPY_ID,
        name="Office-Test-Copy",
        source_project_id=REFERENCE_ID,
        reference_project_id=REFERENCE_ID
    )


def test_r01_successful_registration(isolated_registry):

    result = register_copy()

    assert result["project_id"] == COPY_ID

    assert isolated_registry.exists()

    assert project_registry.is_registered_experimental_project(
        COPY_ID,
        REFERENCE_ID
    ) is True


def test_r02_missing_registry_is_empty(isolated_registry):

    registry = project_registry.load_registry()

    assert registry["projects"] == []


def test_r03_reference_cannot_be_registered(isolated_registry):

    with pytest.raises(project_registry.RegistryError):

        project_registry.register_experimental_project(
            project_id=REFERENCE_ID,
            name="Office-Reference",
            source_project_id=REFERENCE_ID,
            reference_project_id=REFERENCE_ID
        )


def test_r04_wrong_source_is_rejected(isolated_registry):

    with pytest.raises(project_registry.RegistryError):

        project_registry.register_experimental_project(
            project_id=COPY_ID,
            name="Office-Test-Copy",
            source_project_id="another-source",
            reference_project_id=REFERENCE_ID
        )


def test_r05_unknown_project_is_rejected(isolated_registry):

    assert project_registry.is_registered_experimental_project(
        "unknown-project",
        REFERENCE_ID
    ) is False


def test_r06_registration_survives_reload(isolated_registry):

    register_copy()

    loaded = project_registry.load_registry()

    assert len(loaded["projects"]) == 1

    assert loaded["projects"][0]["project_id"] == COPY_ID


def test_r07_duplicate_registration_rejected(isolated_registry):

    register_copy()

    with pytest.raises(project_registry.RegistryError):

        register_copy()


def test_r08_revoked_project_is_rejected(isolated_registry):

    register_copy()

    assert project_registry.revoke_experimental_project(
        COPY_ID
    ) is True

    assert project_registry.is_registered_experimental_project(
        COPY_ID,
        REFERENCE_ID
    ) is False


def test_r09_corrupted_registry_fails_closed(isolated_registry):

    isolated_registry.write_text(
        "{invalid-json",
        encoding="utf-8"
    )

    assert project_registry.is_registered_experimental_project(
        COPY_ID,
        REFERENCE_ID
    ) is False


def test_r10_reference_never_approved(isolated_registry):

    register_copy()

    assert project_registry.is_registered_experimental_project(
        REFERENCE_ID,
        REFERENCE_ID
    ) is False


def test_r11_registration_creates_valid_metadata(isolated_registry):

    result = register_copy()

    assert result["created_by_agent"] is True

    assert result["recovery_allowed"] is True

    assert result["source_project_id"] == REFERENCE_ID

    assert "created_at" in result