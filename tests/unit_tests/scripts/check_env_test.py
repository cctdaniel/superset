# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.
import subprocess
from unittest.mock import patch

import pytest
from packaging.version import Version


@pytest.fixture
def check_env():
    """Import the check-env module dynamically since the filename contains a hyphen."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("check_env", "scripts/check-env.py")
    assert spec is not None
    assert spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_requirement_get_version_uses_list_not_shell(check_env: object) -> None:
    """Verify that Requirement.get_version passes an argv list to check_output."""
    with patch("subprocess.check_output", return_value=b"Python 3.10.5\n") as mock_co:
        req = check_env.Requirement(  # type: ignore[attr-defined]
            "python",
            (Version("3.10.0"), Version("3.10.999")),
            (Version("3.9.0"), Version("3.11.999")),
            "backend",
            ["python", "--version"],
        )
        mock_co.assert_called_once_with(["python", "--version"])
        assert req.version == "3.10.5"
        assert "Ideal" in req.status


def test_requirement_handles_file_not_found(check_env: object) -> None:
    """When the executable is missing, get_version returns None gracefully."""
    with patch("subprocess.check_output", side_effect=FileNotFoundError):
        req = check_env.Requirement(  # type: ignore[attr-defined]
            "missing-tool",
            (Version("1.0.0"), Version("9.9.9")),
            (Version("1.0.0"), Version("9.9.9")),
            "backend",
            ["nonexistent-binary", "--version"],
        )
        assert req.version is None
        assert "Not Installed" in req.status


def test_requirement_handles_called_process_error(check_env: object) -> None:
    """When the command fails, get_version returns None gracefully."""
    with patch(
        "subprocess.check_output",
        side_effect=subprocess.CalledProcessError(1, "cmd"),
    ):
        req = check_env.Requirement(  # type: ignore[attr-defined]
            "failing-tool",
            (Version("1.0.0"), Version("9.9.9")),
            (Version("1.0.0"), Version("9.9.9")),
            "backend",
            ["failing-binary", "--version"],
        )
        assert req.version is None
        assert "Not Installed" in req.status


def test_get_docker_platform_uses_list_not_shell(check_env: object) -> None:
    """Verify that get_docker_platform passes an argv list to check_output."""
    with patch("subprocess.check_output", return_value=b"Docker Desktop\n") as mock_co:
        result = check_env.get_docker_platform()  # type: ignore[attr-defined]
        mock_co.assert_called_once_with(
            ["docker", "info", "--format", "{{.OperatingSystem}}"],
        )
        assert "Docker Desktop" in result


def test_get_docker_platform_not_installed(check_env: object) -> None:
    """When docker is not installed, get_docker_platform reports not detected."""
    with patch("subprocess.check_output", side_effect=FileNotFoundError):
        result = check_env.get_docker_platform()  # type: ignore[attr-defined]
        assert "Not Detected" in result


def test_requirement_version_post_process(check_env: object) -> None:
    """Verify that version_post_process is applied before extracting the version."""
    with patch(
        "subprocess.check_output",
        return_value=b"Docker version 24.0.7, build afdd53b\n",
    ):
        req = check_env.Requirement(  # type: ignore[attr-defined]
            "docker",
            (Version("20.10.0"), Version("999.999.999")),
            (Version("19.0.0"), Version("999.999.999")),
            "docker",
            ["docker", "--version"],
            lambda v: v.split(",")[0],
        )
        assert req.version == "24.0.7"
