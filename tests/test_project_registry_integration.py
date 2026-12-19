import pytest

from GNS import gns3_client
from GNS import project_registry


REFERENCE_ID = "reference-001"
COPY_ID = "copy-001"

REFERENCE_NAME = "Office-Reference"
COPY_NAME = "Office-Integration-Test"


@pytest.fixture
def integration_setup(tmp_path, monkeypatch):
    """
    Isolate the registry and mock GNS3 API calls.

    No real GNS3 server is used.
    """

    registry_path = (
        tmp_path / "experimental_projects.json"
    )

    monkeypatch.setattr(
        project_registry,
        "REGISTRY_PATH",
        registry_path
    )

    # Disable manually approved project IDs.
    monkeypatch.setenv(
        "GNS3_RECOVERY_PROJECT_IDS",
        ""
    )

    projects = [
        {
            "project_id": REFERENCE_ID,
            "name": REFERENCE_NAME
        }
    ]

    def fake_get_projects():
        return {
            "projects": list(projects)
        }

    def fake_get_topology(project_id):
        return {
            "project_id": project_id,
            "topology": {
                "nodes": [
                    {
                        "name": "PC1",
                        "type": "vpcs",
                        "status": "stopped"
                    },
                    {
                        "name": "Switch1",
                        "type": "ethernet_switch",
                        "status": "started"
                    }
                ],
                "links": []
            }
        }

    monkeypatch.setattr(
        gns3_client,
        "get_projects",
        fake_get_projects
    )

    monkeypatch.setattr(
        gns3_client,
        "get_topology",
        fake_get_topology
    )

    post_calls = []

    class FakeResponse:

        def __init__(self, data):
            self.data = data

        def raise_for_status(self):
            pass

        def json(self):
            return self.data

    def fake_post(url, **kwargs):

        post_calls.append({
            "url": url,
            "kwargs": kwargs
        })

        # Simulate successful project duplication.
        projects.append({
            "project_id": COPY_ID,
            "name": COPY_NAME
        })

        return FakeResponse({
            "project_id": COPY_ID,
            "name": COPY_NAME
        })

    monkeypatch.setattr(
        gns3_client.requests,
        "post",
        fake_post
    )

    return {
        "registry_path": registry_path,
        "projects": projects,
        "post_calls": post_calls
    }


# --------------------------------------------------
# TEST 1: Successful cloning registers the project
# --------------------------------------------------

def test_cloning_registers_project(
    integration_setup
):
    """
    A successfully created GNS3 copy must be
    automatically registered.
    """

    result = gns3_client.duplicate_project(
        REFERENCE_ID,
        COPY_NAME
    )

    assert result["success"] is True
    assert result["registered"] is True

    assert result["copy_project_id"] == COPY_ID

    # Registry file must be created.
    assert integration_setup["registry_path"].exists()

    # New copy must have recovery permission.
    assert project_registry.is_registered_experimental_project(
        COPY_ID,
        REFERENCE_ID
    ) is True

    # GNS3 duplication should be requested only once.
    assert len(integration_setup["post_calls"]) == 1

    print(
        "PASS: Cloning automatically registered "
        "the experimental project."
    )


# --------------------------------------------------
# TEST 2: Recovery checks project authorization
# --------------------------------------------------

def test_recovery_authorization(
    integration_setup,
    monkeypatch
):
    """
    Unregistered projects must be blocked.

    Registered projects must pass the permission
    check and reach topology validation.
    """

    integration_setup["projects"].append({
        "project_id": COPY_ID,
        "name": COPY_NAME
    })

    # 1. Try recovery without registration.
    blocked = gns3_client.restore_missing_link(
        REFERENCE_ID,
        COPY_ID
    )

    assert blocked["error"] == "RECOVERY_NOT_ALLOWED"

    # 2. Register the experimental copy.
    project_registry.register_experimental_project(
        project_id=COPY_ID,
        name=COPY_NAME,
        source_project_id=REFERENCE_ID,
        reference_project_id=REFERENCE_ID
    )

    # 3. Detect whether permission check was passed.
    comparison_calls = []

    def fake_compare(source_id, copy_id, fetch_topology):

        comparison_calls.append(
            (source_id, copy_id)
        )

        # Stop after authorization.
        # This test does not modify network links.
        return {
            "error": "TEST_TOPOLOGY_CHECK_REACHED"
        }

    monkeypatch.setattr(
        gns3_client,
        "compare_topologies",
        fake_compare
    )

    allowed = gns3_client.restore_missing_link(
        REFERENCE_ID,
        COPY_ID
    )

    assert allowed["error"] == "TEST_TOPOLOGY_CHECK_REACHED"

    assert comparison_calls == [
        (REFERENCE_ID, COPY_ID)
    ]

    # No modifying API request should occur.
    assert len(integration_setup["post_calls"]) == 0

    print(
        "PASS: Unregistered copy blocked; "
        "registered copy passed authorization."
    )


# --------------------------------------------------
# TEST 3: Registry failure does not repeat cloning
# --------------------------------------------------

def test_registration_failure_does_not_repeat_clone(
    integration_setup,
    monkeypatch
):
    """
    If GNS3 creates a project but registry
    registration fails, cloning must not be repeated.
    """

    def failed_registration(**kwargs):

        raise project_registry.RegistryError(
            "Simulated registry write failure."
        )

    monkeypatch.setattr(
        gns3_client,
        "register_experimental_project",
        failed_registration
    )

    result = gns3_client.duplicate_project(
        REFERENCE_ID,
        COPY_NAME
    )

    # GNS3 copy was successfully created.
    assert result["success"] is True

    # Registration failed.
    assert result["registered"] is False

    assert result["error"] == "REGISTRATION_FAILED"

    # Important: no automatic second clone.
    assert len(integration_setup["post_calls"]) == 1

    # Registry should remain empty.
    registry = project_registry.load_registry()

    assert registry["projects"] == []

    print(
        "PASS: Registration failure reported; "
        "GNS3 cloning was not repeated."
    )
