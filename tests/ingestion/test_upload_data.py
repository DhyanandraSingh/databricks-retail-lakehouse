from unittest.mock import Mock

import pytest

from src.ingestion import upload_data


@pytest.fixture
def local_file(tmp_path):
    path = tmp_path / "orders.json"
    path.write_bytes(b'{"order_id": "ORD001"}\n')

    return path


def test_identical_file_skipped(local_file, monkeypatch):
    client = Mock()

    checksum = upload_data.calculate_checksum(local_file.read_bytes())

    monkeypatch.setattr(
        upload_data,
        "remote_checksum",
        lambda *args: checksum,
    )

    result = upload_data.upload_file(
        client,
        local_file,
        "/remote/orders.json",
    )

    assert result == "SKIPPED"
    client.files.upload.assert_not_called()


def test_new_file_uploaded(local_file, monkeypatch):
    client = Mock()

    checksum = upload_data.calculate_checksum(local_file.read_bytes())

    monkeypatch.setattr(
        upload_data,
        "remote_checksum",
        Mock(side_effect=[None, checksum]),
    )

    result = upload_data.upload_file(
        client,
        local_file,
        "/remote/orders.json",
    )

    assert result == "UPLOADED"
    client.files.upload.assert_called_once()


def test_conflicting_order_file(local_file, monkeypatch):
    client = Mock()

    monkeypatch.setattr(
        upload_data,
        "remote_checksum",
        lambda *args: "different_checksum",
    )

    with pytest.raises(RuntimeError):
        upload_data.upload_file(
            client,
            local_file,
            "/remote/orders.json",
            overwrite=False,
        )

    client.files.upload.assert_not_called()


def test_customer_snapshot_replacement(local_file, monkeypatch):
    client = Mock()

    checksum = upload_data.calculate_checksum(local_file.read_bytes())

    monkeypatch.setattr(
        upload_data,
        "remote_checksum",
        Mock(side_effect=["old_checksum", checksum]),
    )

    result = upload_data.upload_file(
        client,
        local_file,
        "/remote/customers.csv",
        overwrite=True,
    )

    assert result == "UPLOADED"
    assert client.files.upload.call_args.kwargs["overwrite"] is True


def test_checksum_verification_failure(local_file, monkeypatch):
    client = Mock()

    monkeypatch.setattr(
        upload_data,
        "remote_checksum",
        Mock(side_effect=[None, "incorrect_checksum"]),
    )

    with pytest.raises(RuntimeError, match="Checksum verification"):
        upload_data.upload_file(
            client,
            local_file,
            "/remote/orders.json",
        )
