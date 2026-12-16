"""
Backend Routes - Gerenciamento de Filtros Personalizados (Grupos de Hosts)
===============================================================================
Fornece CRUD de grupos, associação N:N individual e em lote, e contadores
agregados para a listagem de hosts.
"""

from datetime import datetime, timezone
import os
import re
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import case, func
from sqlalchemy.orm import Session

from Backend.database import get_db
from Backend.dependencies import get_current_user
from Backend.models import Host, HostGroup, HostGroupMember, User
from Backend.schemas import (
    HostGroupCreate,
    HostGroupMembersRequest,
    HostGroupsSyncRequest,
    HostGroupUpdate,
)

router = APIRouter(tags=["Host Groups"])

ALLOWED_GROUP_ICONS = (
    "folder",
    "server",
    "layers",
    "network",
    "database",
    "shield",
    "cpu",
    "globe",
)
_COLOR_HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def get_groups_scope() -> str:
    """Retorna o escopo configurado para grupos ('global' ou 'user')."""
    scope = (os.getenv("NETSPOT_GROUPS_SCOPE", "global") or "global").strip().lower()
    return "user" if scope == "user" else "global"


def visible_groups_query(db: Session, user: User):
    """Retorna query base de HostGroup filtrada conforme o escopo configurado."""
    user_id = getattr(user, "id", None)
    query = db.query(HostGroup)
    if get_groups_scope() == "user":
        return query.filter(HostGroup.created_by == user_id)
    return query.filter((HostGroup.is_global.is_(True)) | (HostGroup.created_by == user_id))


def _validate_group_name(raw: str | None) -> tuple[str, str]:
    clean = (raw or "").strip()
    if not clean:
        raise HTTPException(status_code=400, detail="Nome do grupo é obrigatório")
    if len(clean) > 80:
        raise HTTPException(status_code=400, detail="Nome do grupo não pode exceder 80 caracteres")
    return clean, clean.lower()


def _validate_color(raw: str | None) -> str:
    clean = (raw or "").strip()
    if not clean:
        return "#1a73e8"
    if not _COLOR_HEX_RE.match(clean):
        raise HTTPException(status_code=400, detail="Cor inválida. Utilize formato hexadecimal #RRGGBB")
    return clean.lower()


def _validate_icon(raw: str | None) -> str:
    clean = (raw or "").strip().lower()
    if not clean:
        return "folder"
    if clean not in ALLOWED_GROUP_ICONS:
        raise HTTPException(status_code=400, detail="Ícone de grupo inválido")
    return clean


def _get_group_counts_map(db: Session, group_ids: list[int]) -> dict[int, dict]:
    """Calcula total de hosts ativos e contagens por status por grupo em 1 única query."""
    if not group_ids:
        return {}

    rows = (
        db.query(
            HostGroupMember.group_id,
            func.count(Host.id).label("total_hosts"),
            func.sum(case((Host.status == "UP", 1), else_=0)).label("online_count"),
            func.sum(case((Host.status == "DOWN", 1), else_=0)).label("offline_count"),
            func.sum(case((Host.status == "DEGRADED", 1), else_=0)).label("degraded_count"),
        )
        .join(Host, Host.id == HostGroupMember.host_id)
        .filter(HostGroupMember.group_id.in_(group_ids), Host.active.is_(True))
        .group_by(HostGroupMember.group_id)
        .all()
    )

    counts: dict[int, dict] = {}
    for row in rows:
        counts[int(row.group_id)] = {
            "total_hosts": int(row.total_hosts or 0),
            "online_count": int(row.online_count or 0),
            "offline_count": int(row.offline_count or 0),
            "degraded_count": int(row.degraded_count or 0),
        }
    return counts


def serialize_host_group(group: HostGroup, counts: dict | None = None) -> dict:
    c = counts or {}
    return {
        "id": group.id,
        "name": group.name,
        "color": group.color or "#1a73e8",
        "icon": group.icon or "folder",
        "is_global": bool(group.is_global),
        "created_by": group.created_by,
        "created_at": group.created_at.isoformat() if group.created_at else None,
        "updated_at": group.updated_at.isoformat() if group.updated_at else None,
        "total_hosts": int(c.get("total_hosts", 0)),
        "online_count": int(c.get("online_count", 0)),
        "offline_count": int(c.get("offline_count", 0)),
        "degraded_count": int(c.get("degraded_count", 0)),
    }


def attach_host_groups(db: Session, hosts: list[Host], user: User) -> None:
    """Anexa a lista de grupos visíveis a cada host em lote (evita N+1 queries)."""
    if not hosts:
        return

    host_ids = [h.id for h in hosts if getattr(h, "id", None) is not None]
    if not host_ids:
        for h in hosts:
            h.groups = []
        return

    user_id = getattr(user, "id", None)
    query = (
        db.query(HostGroupMember.host_id, HostGroup)
        .join(HostGroup, HostGroup.id == HostGroupMember.group_id)
        .filter(HostGroupMember.host_id.in_(host_ids))
    )
    if get_groups_scope() == "user":
        query = query.filter(HostGroup.created_by == user_id)
    else:
        query = query.filter((HostGroup.is_global.is_(True)) | (HostGroup.created_by == user_id))

    rows = query.order_by(HostGroup.name.asc()).all()

    by_host: dict[int, list[dict]] = {}
    for host_id, grp in rows:
        by_host.setdefault(int(host_id), []).append({
            "id": grp.id,
            "name": grp.name,
            "color": grp.color or "#1a73e8",
            "icon": grp.icon or "folder",
        })

    for h in hosts:
        h.groups = by_host.get(int(h.id), [])


def _normalize_host_ids(raw_ids: list[int] | None) -> list[int]:
    unique_ids: list[int] = []
    seen: set[int] = set()
    for val in raw_ids or []:
        try:
            hid = int(val)
        except (TypeError, ValueError):
            raise HTTPException(status_code=400, detail=f"ID de host inválido: {val}")
        if hid > 0 and hid not in seen:
            seen.add(hid)
            unique_ids.append(hid)
    if not unique_ids:
        raise HTTPException(status_code=400, detail="Nenhum host válido informado")
    return unique_ids


def _get_visible_group_or_404(db: Session, group_id: int, user: User) -> HostGroup:
    group = visible_groups_query(db, user).filter(HostGroup.id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Grupo não encontrado")
    return group


@router.get("/host-groups")
def list_host_groups(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    groups = visible_groups_query(db, user).order_by(HostGroup.name.asc()).all()
    counts_map = _get_group_counts_map(db, [g.id for g in groups])
    return [serialize_host_group(g, counts_map.get(g.id)) for g in groups]


@router.post("/host-groups", status_code=status.HTTP_201_CREATED)
def create_host_group(
    data: HostGroupCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    name, name_norm = _validate_group_name(data.name)
    color = _validate_color(data.color)
    icon = _validate_icon(data.icon)

    duplicate = visible_groups_query(db, user).filter(HostGroup.name_normalized == name_norm).first()
    if duplicate:
        raise HTTPException(status_code=409, detail="Já existe um grupo com esse nome")

    scope = get_groups_scope()
    is_global = False if scope == "user" else (True if data.is_global is None else bool(data.is_global))

    group = HostGroup(
        name=name,
        name_normalized=name_norm,
        color=color,
        icon=icon,
        is_global=is_global,
        created_by=getattr(user, "id", None),
    )
    db.add(group)
    db.commit()
    db.refresh(group)
    return serialize_host_group(group)


@router.put("/host-groups/{group_id}")
def update_host_group(
    group_id: int,
    data: HostGroupUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    group = _get_visible_group_or_404(db, group_id, user)

    if data.name is not None:
        name, name_norm = _validate_group_name(data.name)
        duplicate = (
            visible_groups_query(db, user)
            .filter(HostGroup.name_normalized == name_norm, HostGroup.id != group.id)
            .first()
        )
        if duplicate:
            raise HTTPException(status_code=409, detail="Já existe um grupo com esse nome")
        group.name = name
        group.name_normalized = name_norm

    if data.color is not None:
        group.color = _validate_color(data.color)

    if data.icon is not None:
        group.icon = _validate_icon(data.icon)

    group.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
    db.commit()
    db.refresh(group)

    counts_map = _get_group_counts_map(db, [group.id])
    return serialize_host_group(group, counts_map.get(group.id))


@router.delete("/host-groups/{group_id}")
def delete_host_group(
    group_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    group = _get_visible_group_or_404(db, group_id, user)

    # Remove explicitamente apenas as associações para manter os hosts intactos
    db.query(HostGroupMember).filter(HostGroupMember.group_id == group.id).delete(synchronize_session=False)
    db.delete(group)
    db.commit()

    return {
        "detail": "Grupo excluído com sucesso",
        "deleted_group_id": group_id,
    }


@router.post("/host-groups/{group_id}/members")
def add_group_members(
    group_id: int,
    data: HostGroupMembersRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    group = _get_visible_group_or_404(db, group_id, user)
    requested_ids = _normalize_host_ids(data.host_ids)

    active_host_ids = {
        int(row[0])
        for row in db.query(Host.id)
        .filter(Host.id.in_(requested_ids), Host.active.is_(True))
        .all()
    }
    if not active_host_ids:
        raise HTTPException(status_code=404, detail="Nenhum host ativo encontrado para os IDs informados")

    existing_member_ids = {
        int(row[0])
        for row in db.query(HostGroupMember.host_id)
        .filter(
            HostGroupMember.group_id == group.id,
            HostGroupMember.host_id.in_(active_host_ids),
        )
        .all()
    }

    user_id = getattr(user, "id", None)
    to_add = [hid for hid in requested_ids if hid in active_host_ids and hid not in existing_member_ids]
    for hid in to_add:
        db.add(HostGroupMember(group_id=group.id, host_id=hid, added_by=user_id))

    if to_add:
        db.commit()

    counts_map = _get_group_counts_map(db, [group.id])
    total_hosts = counts_map.get(group.id, {}).get("total_hosts", 0)
    return {
        "detail": f"{len(to_add)} host(s) adicionado(s) ao grupo '{group.name}'",
        "group_id": group.id,
        "added_count": len(to_add),
        "already_member_count": len(existing_member_ids),
        "total_hosts": total_hosts,
    }


def _remove_group_members_impl(
    group_id: int,
    data: HostGroupMembersRequest,
    db: Session,
    user: User,
) -> dict:
    group = _get_visible_group_or_404(db, group_id, user)
    requested_ids = _normalize_host_ids(data.host_ids)

    removed_count = (
        db.query(HostGroupMember)
        .filter(
            HostGroupMember.group_id == group.id,
            HostGroupMember.host_id.in_(requested_ids),
        )
        .delete(synchronize_session=False)
    )
    db.commit()

    counts_map = _get_group_counts_map(db, [group.id])
    total_hosts = counts_map.get(group.id, {}).get("total_hosts", 0)
    return {
        "detail": f"{removed_count} host(s) removido(s) do grupo '{group.name}'",
        "group_id": group.id,
        "removed_count": int(removed_count or 0),
        "total_hosts": total_hosts,
    }


@router.delete("/host-groups/{group_id}/members")
def remove_group_members(
    group_id: int,
    data: HostGroupMembersRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return _remove_group_members_impl(group_id, data, db, user)


@router.post("/host-groups/{group_id}/members/remove")
def remove_group_members_post(
    group_id: int,
    data: HostGroupMembersRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return _remove_group_members_impl(group_id, data, db, user)


@router.put("/hosts/{host_id}/groups")
def sync_host_groups(
    host_id: int,
    data: HostGroupsSyncRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    host = db.query(Host).filter(Host.id == host_id, Host.active.is_(True)).first()
    if not host:
        raise HTTPException(status_code=404, detail="Host não encontrado")

    target_group_ids: list[int] = []
    seen: set[int] = set()
    for raw_gid in data.group_ids or []:
        try:
            gid = int(raw_gid)
        except (TypeError, ValueError):
            raise HTTPException(status_code=400, detail=f"ID de grupo inválido: {raw_gid}")
        if gid > 0 and gid not in seen:
            seen.add(gid)
            target_group_ids.append(gid)

    visible_groups = visible_groups_query(db, user).order_by(HostGroup.name.asc()).all()
    visible_by_id = {int(g.id): g for g in visible_groups}

    missing_ids = [gid for gid in target_group_ids if gid not in visible_by_id]
    if missing_ids:
        raise HTTPException(status_code=404, detail="Um ou mais grupos informados não foram encontrados")

    visible_ids = list(visible_by_id.keys())
    if visible_ids:
        current_visible_ids = {
            int(row[0])
            for row in db.query(HostGroupMember.group_id)
            .filter(
                HostGroupMember.host_id == host.id,
                HostGroupMember.group_id.in_(visible_ids),
            )
            .all()
        }
    else:
        current_visible_ids = set()

    target_set = set(target_group_ids)
    to_remove = current_visible_ids - target_set
    to_add = [gid for gid in target_group_ids if gid not in current_visible_ids]

    if to_remove:
        db.query(HostGroupMember).filter(
            HostGroupMember.host_id == host.id,
            HostGroupMember.group_id.in_(to_remove),
        ).delete(synchronize_session=False)

    user_id = getattr(user, "id", None)
    for gid in to_add:
        db.add(HostGroupMember(group_id=gid, host_id=host.id, added_by=user_id))

    if to_remove or to_add:
        db.commit()

    attached = [
        {
            "id": visible_by_id[gid].id,
            "name": visible_by_id[gid].name,
            "color": visible_by_id[gid].color or "#1a73e8",
            "icon": visible_by_id[gid].icon or "folder",
        }
        for gid in visible_ids
        if gid in target_set
    ]
    return {
        "host_id": host.id,
        "groups": attached,
    }
