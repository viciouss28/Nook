import pytest

from nook.core.initializer import (
    initialize_project,
    ProjectAlreadyExistsError,
)
from unittest.mock import MagicMock

def test_initializer_existing_project(tmp_path):
    project = tmp_path / "MyProject"

    (project / ".nook").mkdir(parents=True)

    with pytest.raises(ProjectAlreadyExistsError):
        initialize_project(project)


def test_initializer_creates_project(tmp_path, monkeypatch):
    project = tmp_path / "MyProject"
    project.mkdir()

    config_path = project / ".nook" / "config.toml"
    engine = MagicMock()

    monkeypatch.setattr(
        "nook.core.initializer.get_engine",
        lambda: engine
    )

    create_schema = MagicMock()
    upgrade = MagicMock()

    monkeypatch.setattr(
        "nook.core.initializer.create_project_schema",
        create_schema
    )

    monkeypatch.setattr(
        "nook.core.initializer.upgrade_database",
        upgrade
    )

    assert initialize_project(project) == project

    assert (project / ".nook").is_dir()
    assert config_path.is_file()

    config = config_path.read_text()
    assert 'name = "MyProject"' in config
    assert 'version = "1"' in config

    create_schema.assert_called_once()
    upgrade.assert_called_once()
    engine.dispose.assert_called_once()


def test_initializer_nested(tmp_path):
    project = tmp_path / "MyProject"
    nested = project / "A" / "backend"

    (project/ ".nook").mkdir(parents = True)
    nested.mkdir(parents=True)

    with pytest.raises(ProjectAlreadyExistsError):
        initialize_project(nested)


def test_initializer_cleans_up_on_migration_failure(tmp_path, monkeypatch):
    project = tmp_path / "MyProject"
    project.mkdir()

    engine = MagicMock()
    create_schema = MagicMock()
    drop_schema = MagicMock()
    upgrade = MagicMock(side_effect=RuntimeError("Migration failed"))

    monkeypatch.setattr(
        "nook.core.initializer.get_engine",
        lambda: engine
    )
    monkeypatch.setattr(
        "nook.core.initializer.create_project_schema",
        create_schema
    )
    monkeypatch.setattr(
        "nook.core.initializer.drop_project_schema",
        drop_schema
    )
    monkeypatch.setattr(
        "nook.core.initializer.upgrade_database",
        upgrade
    )

    with pytest.raises(RuntimeError, match="Migration failed"):
        initialize_project(project)

    assert not (project / ".nook").exists()

    create_schema.assert_called_once()
    drop_schema.assert_called_once_with(
        engine,
        create_schema.call_args.args[1]
    )
    upgrade.assert_called_once()
    engine.dispose.assert_called_once()
