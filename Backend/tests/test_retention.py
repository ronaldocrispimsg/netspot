"""
Backend Test Suite - Testes da Politica de Retencao e Purga de Dados
===============================================================================
Testa a leitura de dias de retencao no .env, calculo de data de corte e
desativacao quando NETSPOT_RETENTION_DAYS=0.
"""

from unittest.mock import AsyncMock, MagicMock
import os
import pytest
from Backend.services.retention_service import get_retention_days, purge_old_data


@pytest.fixture
def mock_async_db():
    session = AsyncMock()
    mock_result = MagicMock()
    mock_result.rowcount = 10
    session.execute.return_value = mock_result
    return session


def test_get_retention_days_default():
    """Testa valor padrao de retencao quando nao configurado."""
    if "NETSPOT_RETENTION_DAYS" in os.environ:
        old_val = os.environ.pop("NETSPOT_RETENTION_DAYS")
    else:
        old_val = None

    try:
        assert get_retention_days() == 30
    finally:
        if old_val is not None:
            os.environ["NETSPOT_RETENTION_DAYS"] = old_val


def test_get_retention_days_custom():
    """Testa leitura de valor customizado no .env."""
    os.environ["NETSPOT_RETENTION_DAYS"] = "60"
    assert get_retention_days() == 60

    os.environ["NETSPOT_RETENTION_DAYS"] = "0"
    assert get_retention_days() == 0


@pytest.mark.asyncio
async def test_purge_old_data_disabled(mock_async_db):
    """Testa se NETSPOT_RETENTION_DAYS=0 desativa a purga sem deletar registros."""
    os.environ["NETSPOT_RETENTION_DAYS"] = "0"
    res = await purge_old_data(mock_async_db)

    assert res["status"] == "disabled"
    assert res["check_results"] == 0
    assert res["snmp_metrics"] == 0
    assert not mock_async_db.execute.called


@pytest.mark.asyncio
async def test_purge_old_data_enabled(mock_async_db):
    """Testa a execucao da purga quando NETSPOT_RETENTION_DAYS > 0."""
    os.environ["NETSPOT_RETENTION_DAYS"] = "30"
    res = await purge_old_data(mock_async_db)

    assert res["status"] == "enabled"
    assert res.get("status") != "error"
    assert res["retention_days"] == 30
    assert "cutoff_date" in res
    assert res["check_results"] == 10
    assert res["snmp_metrics"] == 10
    assert res["alerts"] == 10
    assert res["incidents"] == 10
    assert mock_async_db.commit.called


@pytest.mark.asyncio
async def test_purge_old_data_handles_database_error():
    """Testa se excecao na execucao aciona rollback e retorna status error."""
    os.environ["NETSPOT_RETENTION_DAYS"] = "30"
    failing_db = AsyncMock()
    failing_db.execute.side_effect = RuntimeError("Conexao perdida")

    res = await purge_old_data(failing_db)

    assert res["status"] == "error"
    assert "Conexao perdida" in res["error"]
    assert failing_db.rollback.called


def test_get_max_check_history_default_and_custom(monkeypatch):
    """Testa padrao (30000), valor customizado, desativacao (0) e valor invalido."""
    from Backend.scheduler import get_max_check_history

    monkeypatch.delenv("NETSPOT_MAX_CHECK_HISTORY", raising=False)
    assert get_max_check_history() == 30000

    monkeypatch.setenv("NETSPOT_MAX_CHECK_HISTORY", "")
    assert get_max_check_history() == 30000

    monkeypatch.setenv("NETSPOT_MAX_CHECK_HISTORY", "invalido")
    assert get_max_check_history() == 30000

    monkeypatch.setenv("NETSPOT_MAX_CHECK_HISTORY", "1500")
    assert get_max_check_history() == 1500

    monkeypatch.setenv("NETSPOT_MAX_CHECK_HISTORY", "0")
    assert get_max_check_history() == 0


@pytest.mark.asyncio
async def test_cleanup_old_data_skips_trim_when_max_history_zero(monkeypatch):
    """Testa se NETSPOT_MAX_CHECK_HISTORY=0 impede a execucao de trim_history."""
    from unittest.mock import patch
    from Backend import scheduler

    monkeypatch.setenv("NETSPOT_RETENTION_DAYS", "0")
    monkeypatch.setenv("NETSPOT_MAX_CHECK_HISTORY", "0")

    mock_session = AsyncMock()
    mock_cm = AsyncMock()
    mock_cm.__aenter__.return_value = mock_session
    mock_cm.__aexit__.return_value = False

    with patch.object(scheduler, "AsyncSessionLocal", return_value=mock_cm), \
         patch.object(scheduler, "trim_history", new_callable=AsyncMock) as mock_trim:
        await scheduler.cleanup_old_data()

    assert not mock_trim.called
    assert not mock_session.execute.called


@pytest.mark.asyncio
async def test_cleanup_old_data_trims_when_max_history_positive(monkeypatch):
    """Testa se NETSPOT_MAX_CHECK_HISTORY > 0 executa trim_history com o limite configurado."""
    from unittest.mock import patch
    from Backend import scheduler

    monkeypatch.setenv("NETSPOT_RETENTION_DAYS", "0")
    monkeypatch.setenv("NETSPOT_MAX_CHECK_HISTORY", "250")

    fake_host = MagicMock()
    fake_host.id = 7
    fake_res = MagicMock()
    fake_res.scalars.return_value.all.return_value = [fake_host]

    mock_session = AsyncMock()
    mock_session.execute.return_value = fake_res
    mock_cm = AsyncMock()
    mock_cm.__aenter__.return_value = mock_session
    mock_cm.__aexit__.return_value = False

    with patch.object(scheduler, "AsyncSessionLocal", return_value=mock_cm), \
         patch.object(scheduler, "trim_history", new_callable=AsyncMock) as mock_trim:
        await scheduler.cleanup_old_data()

    assert mock_trim.call_count == 4
    called_types = [call.args[2] for call in mock_trim.call_args_list]
    assert called_types == ["ping", "tcp", "http", "dns"]
    assert all(call.kwargs.get("limit") == 250 for call in mock_trim.call_args_list)
    assert mock_session.commit.called
