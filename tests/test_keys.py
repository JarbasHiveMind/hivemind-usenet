"""The private PGP key of a node stays with the account that runs the node."""
import os
import stat

import pytest

from hivemind_usenet.client import HiveMindUsenetClient
from hivemind_usenet.wormhole import UsenetWormhole

CONFIG = {"server_url": "localhost"}


@pytest.fixture
def key_dir(tmp_path, monkeypatch):
    """The key folder in the data directory of the user, under the usual umask."""
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    previous = os.umask(0o022)
    yield tmp_path / "hivemind"
    os.umask(previous)


def _mode(path):
    return stat.S_IMODE(path.stat().st_mode)


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="hivemind-usenet#22")
@pytest.mark.parametrize("node, name", [
    (UsenetWormhole, "hivemind_usenet_wormhole.asc"),
    (HiveMindUsenetClient, "hivemind_usenet_client.asc"),
])
def test_the_default_key_is_in_the_data_directory_and_only_its_owner_reads_it(key_dir, node, name):
    node(config=CONFIG)._build_carrier()

    assert (key_dir / name).is_file()
    assert _mode(key_dir / name) == 0o600


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="hivemind-usenet#22")
def test_only_the_owner_reads_a_key_made_at_a_configured_path(key_dir, tmp_path):
    key = tmp_path / "node.asc"

    UsenetWormhole(config={**CONFIG, "key_path": str(key)})._build_carrier()

    assert _mode(key) == 0o600
