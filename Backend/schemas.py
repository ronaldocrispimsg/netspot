from pydantic import BaseModel
from typing import Optional, List

class LoginRequest(BaseModel):
    username: str
    password: str

class PasswordChangeRequest(BaseModel):
    current_password: Optional[str] = None
    new_password: str

class HostUpdate(BaseModel):
    name: Optional[str] = None
    address: str
    port: Optional[int] = None
    ports: Optional[List[int]] = None
    url: Optional[str] = None
    http_url: Optional[str] = None
    http_enabled: Optional[bool] = None
    snmp_enabled: Optional[bool] = None
    snmp_community: Optional[str] = "netspot"

class HostCreate(BaseModel):
    name: str
    address: str
    port: Optional[int] = None
    ports: Optional[List[int]] = None
    url: Optional[str] = None
    http_url: Optional[str] = None
    http_enabled: bool = True
    snmp_enabled: bool = True
    snmp_community: Optional[str] = "netspot"


class NetworkDiscoveryRequest(BaseModel):
    subnet: str


class NetworkImportHostItem(BaseModel):
    name: str
    address: str
    ports: Optional[List[int]] = None
    http_enabled: Optional[bool] = None
    http_url: Optional[str] = None
    snmp_enabled: Optional[bool] = None
    snmp_community: Optional[str] = None


class NetworkImportRequest(BaseModel):
    hosts: List[NetworkImportHostItem]
    snmp_enabled: Optional[bool] = True
    snmp_community: Optional[str] = "netspot"


class BulkDeactivateRequest(BaseModel):
    host_ids: Optional[List[int]] = None
    host_names: Optional[List[str]] = None


class HostGroupCreate(BaseModel):
    name: str
    color: Optional[str] = "#1a73e8"
    icon: Optional[str] = "folder"
    is_global: Optional[bool] = None


class HostGroupUpdate(BaseModel):
    name: Optional[str] = None
    color: Optional[str] = None
    icon: Optional[str] = None


class HostGroupMembersRequest(BaseModel):
    host_ids: List[int]


class HostGroupsSyncRequest(BaseModel):
    group_ids: List[int]



