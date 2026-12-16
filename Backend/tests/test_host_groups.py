"""
Testes automatizados dos filtros personalizados (grupos de hosts),
associação N:N, filtros combinados, contadores agregados e paginação.
"""

from types import SimpleNamespace
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from Backend.database import Base, get_db
from Backend.dependencies import get_current_user
from Backend.main import app
from Backend.models import Host, HostGroup, HostGroupMember, User


def _build_in_memory_env():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    user_a = User(
        username="operador_a",
        password_hash="hash_a",
        attempts=0,
        locked=False,
        must_change_password=False,
    )
    user_b = User(
        username="operador_b",
        password_hash="hash_b",
        attempts=0,
        locked=False,
        must_change_password=False,
    )
    db.add_all([user_a, user_b])
    db.commit()
    db.refresh(user_a)
    db.refresh(user_b)

    current_user_box = {"user": user_a}

    def override_get_db():
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    def override_get_current_user():
        return current_user_box["user"]

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_get_current_user

    client = TestClient(app)
    return SimpleNamespace(
        engine=engine,
        SessionLocal=TestingSessionLocal,
        db=db,
        client=client,
        user_a=user_a,
        user_b=user_b,
        current_user_box=current_user_box,
    )


@pytest.fixture
def groups_env():
    env = _build_in_memory_env()
    try:
        yield env
    finally:
        env.db.close()
        app.dependency_overrides.clear()
        env.engine.dispose()


def _create_host(db, name: str, address: str, status: str = "UP", active: bool = True) -> Host:
    severity_map = {"UP": "HEALTHY", "DEGRADED": "DEGRADED", "DOWN": "CRITICAL"}
    host = Host(
        name=name,
        address=address,
        status=status,
        status_ping="UP" if status == "UP" else "DOWN",
        severity=severity_map.get(status, "UNKNOWN"),
        health_score=100 if status == "UP" else (50 if status == "DEGRADED" else 0),
        active=active,
        baseline_pending=False,
        http_enabled=False,
        snmp_enabled=False,
        snmp_community="netspot",
    )
    db.add(host)
    db.commit()
    db.refresh(host)
    return host


def test_create_rename_update_and_unique_group_name(groups_env):
    client = groups_env.client

    resp = client.post("/host-groups", json={"name": "Cluster", "color": "#7C3AED", "icon": "layers"})
    assert resp.status_code == 201
    created = resp.json()
    assert created["name"] == "Cluster"
    assert created["color"] == "#7c3aed"
    assert created["icon"] == "layers"
    assert created["total_hosts"] == 0

    dup = client.post("/host-groups", json={"name": "  cluster  "})
    assert dup.status_code == 409

    empty = client.post("/host-groups", json={"name": "   "})
    assert empty.status_code == 400

    upd = client.put(
        f"/host-groups/{created['id']}",
        json={"name": "Cluster Produção", "color": "#1e8e3e", "icon": "server"},
    )
    assert upd.status_code == 200
    updated = upd.json()
    assert updated["name"] == "Cluster Produção"
    assert updated["color"] == "#1e8e3e"
    assert updated["icon"] == "server"


def test_add_5_hosts_and_filter_cluster_and_cluster_offline(groups_env):
    client = groups_env.client
    db = groups_env.db

    cluster_hosts = [
        _create_host(db, "node-01", "10.0.1.1", "UP"),
        _create_host(db, "node-02", "10.0.1.2", "UP"),
        _create_host(db, "node-03", "10.0.1.3", "UP"),
        _create_host(db, "node-04", "10.0.1.4", "DOWN"),
        _create_host(db, "node-05", "10.0.1.5", "DEGRADED"),
    ]
    _create_host(db, "fora-up", "10.0.2.1", "UP")
    _create_host(db, "fora-down", "10.0.2.2", "DOWN")

    grp_resp = client.post("/host-groups", json={"name": "Cluster"})
    assert grp_resp.status_code == 201
    group_id = grp_resp.json()["id"]

    add_resp = client.post(
        f"/host-groups/{group_id}/members",
        json={"host_ids": [h.id for h in cluster_hosts]},
    )
    assert add_resp.status_code == 200
    assert add_resp.json()["added_count"] == 5
    assert add_resp.json()["total_hosts"] == 5

    # Idempotência ao adicionar novamente os mesmos hosts
    add_again = client.post(
        f"/host-groups/{group_id}/members",
        json={"host_ids": [cluster_hosts[0].id, cluster_hosts[1].id]},
    )
    assert add_again.status_code == 200
    assert add_again.json()["added_count"] == 0
    assert add_again.json()["total_hosts"] == 5

    # 1. Filtrar apenas pelo grupo "Cluster"
    paged_cluster = client.get(f"/hosts/paged?group_id={group_id}")
    assert paged_cluster.status_code == 200
    data_cluster = paged_cluster.json()
    assert data_cluster["total"] == 5
    assert [h["name"] for h in data_cluster["items"]] == [
        "node-01",
        "node-02",
        "node-03",
        "node-04",
        "node-05",
    ]
    assert data_cluster["status_counts"] == {"all": 5, "UP": 3, "DEGRADED": 1, "DOWN": 1}

    # 2. Combinar "Cluster" + "Offline" (DOWN)
    paged_offline = client.get(f"/hosts/paged?group_id={group_id}&status=DOWN")
    assert paged_offline.status_code == 200
    data_offline = paged_offline.json()
    assert data_offline["total"] == 1
    assert [h["name"] for h in data_offline["items"]] == ["node-04"]
    # Contadores do grupo são preservados para refino no filtro de sistema
    assert data_offline["status_counts"] == {"all": 5, "UP": 3, "DEGRADED": 1, "DOWN": 1}

    # 3. Contadores no endpoint /host-groups
    groups_list = client.get("/host-groups").json()
    assert len(groups_list) == 1
    assert groups_list[0]["total_hosts"] == 5
    assert groups_list[0]["online_count"] == 3
    assert groups_list[0]["offline_count"] == 1
    assert groups_list[0]["degraded_count"] == 1


def test_many_to_many_host_in_multiple_groups_and_sync(groups_env):
    client = groups_env.client
    db = groups_env.db

    h1 = _create_host(db, "core-sw-01", "192.168.10.1", "UP")
    g1 = client.post("/host-groups", json={"name": "Cluster"}).json()["id"]
    g2 = client.post("/host-groups", json={"name": "Core"}).json()["id"]
    g3 = client.post("/host-groups", json={"name": "DMZ"}).json()["id"]

    sync_resp = client.put(f"/hosts/{h1.id}/groups", json={"group_ids": [g1, g2]})
    assert sync_resp.status_code == 200
    assert {g["id"] for g in sync_resp.json()["groups"]} == {g1, g2}

    # O mesmo host aparece tanto em g1 quanto em g2
    assert client.get(f"/hosts/paged?group_id={g1}").json()["total"] == 1
    assert client.get(f"/hosts/paged?group_id={g2}").json()["total"] == 1
    assert client.get(f"/hosts/paged?group_id={g3}").json()["total"] == 0

    # Atualiza para pertencer a g2 e g3 (removendo de g1)
    sync_resp2 = client.put(f"/hosts/{h1.id}/groups", json={"group_ids": [g2, g3]})
    assert sync_resp2.status_code == 200
    assert {g["id"] for g in sync_resp2.json()["groups"]} == {g2, g3}
    assert client.get(f"/hosts/paged?group_id={g1}").json()["total"] == 0
    assert client.get(f"/hosts/paged?group_id={g3}").json()["total"] == 1


def test_group_counters_ignore_inactive_hosts(groups_env):
    client = groups_env.client
    db = groups_env.db

    h1 = _create_host(db, "srv-a", "10.10.0.1", "UP")
    h2 = _create_host(db, "srv-b", "10.10.0.2", "DOWN")
    gid = client.post("/host-groups", json={"name": "Borda"}).json()["id"]
    client.post(f"/host-groups/{gid}/members", json={"host_ids": [h1.id, h2.id]})

    h2.active = False
    db.commit()

    groups = client.get("/host-groups").json()
    assert groups[0]["total_hosts"] == 1
    assert groups[0]["offline_count"] == 0

    paged = client.get(f"/hosts/paged?group_id={gid}").json()
    assert paged["total"] == 1
    assert [h["name"] for h in paged["items"]] == ["srv-a"]


def test_delete_group_preserves_hosts(groups_env):
    client = groups_env.client
    db = groups_env.db

    hosts = [_create_host(db, f"host-{i}", f"10.20.0.{i}", "UP") for i in range(1, 6)]
    gid = client.post("/host-groups", json={"name": "Temporario"}).json()["id"]
    client.post(f"/host-groups/{gid}/members", json={"host_ids": [h.id for h in hosts]})

    del_resp = client.delete(f"/host-groups/{gid}")
    assert del_resp.status_code == 200

    assert db.query(HostGroup).filter(HostGroup.id == gid).first() is None
    assert db.query(HostGroupMember).filter(HostGroupMember.group_id == gid).count() == 0
    assert db.query(Host).filter(Host.active.is_(True)).count() == 5


def test_paged_search_pagination_and_hosts_list_backwards_compat(groups_env):
    client = groups_env.client
    db = groups_env.db

    hosts = [
        _create_host(db, "web-alpha", "10.0.0.10", "UP"),
        _create_host(db, "web-beta", "10.0.0.11", "UP"),
        _create_host(db, "db-gamma", "10.0.0.20", "DOWN"),
    ]
    gid = client.post("/host-groups", json={"name": "Cluster"}).json()["id"]
    client.post(f"/host-groups/{gid}/members", json={"host_ids": [h.id for h in hosts]})

    # Busca por nome/IP dentro do grupo
    search_resp = client.get(f"/hosts/paged?group_id={gid}&search=10.0.0.1")
    assert search_resp.status_code == 200
    assert search_resp.json()["total"] == 2

    # Paginação server-side
    p1 = client.get(f"/hosts/paged?group_id={gid}&page=1&page_size=2").json()
    p2 = client.get(f"/hosts/paged?group_id={gid}&page=2&page_size=2").json()
    assert p1["total"] == 3
    assert p1["total_pages"] == 2
    assert len(p1["items"]) == 2
    assert len(p2["items"]) == 1

    # Retrocompatibilidade de GET /hosts/list retornando lista plana
    legacy_resp = client.get(f"/hosts/list?group_id={gid}")
    assert legacy_resp.status_code == 200
    legacy_data = legacy_resp.json()
    assert isinstance(legacy_data, list)
    assert len(legacy_data) == 3
    assert legacy_data[0]["groups"][0]["name"] == "Cluster"


def test_groups_scope_user_isolation(groups_env, monkeypatch):
    monkeypatch.setenv("NETSPOT_GROUPS_SCOPE", "user")
    client = groups_env.client

    groups_env.current_user_box["user"] = groups_env.user_a
    create_a = client.post("/host-groups", json={"name": "MeuGrupoA"})
    assert create_a.status_code == 201
    group_a_id = create_a.json()["id"]

    # Usuário B não visualiza grupo privado do Usuário A e pode criar o próprio
    groups_env.current_user_box["user"] = groups_env.user_b
    assert client.get("/host-groups").json() == []
    assert client.get(f"/hosts/paged?group_id={group_a_id}").status_code == 404

    create_b = client.post("/host-groups", json={"name": "MeuGrupoA"})
    assert create_b.status_code == 201
    assert len(client.get("/host-groups").json()) == 1
