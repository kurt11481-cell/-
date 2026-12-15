#!/usr/bin/env python3
"""Gemini room launcher (groom-up): start the room once and make sure it ends off with the disks detached.

Run by an elevated Windows task as the local system account, from the hash-pinned copy in the admin folder.
From the user side it only reads two things: the pack record (pack.json) and the data range of the user input
disk. It writes only under the admin folder (records, the two admin disks). Hyper-V is reached through one
PowerShell runner (run_ps) and every command text comes from the named fixed templates in PS.
Any failed check before the change steps leaves the room untouched (fail closed). Once the room was started,
disks are detached only after the room is confirmed off.

Usage (task action, all arguments required):
  pythonw.exe -I -S <admin copy of this file> --job auto --repo <repo> --admin-dir <admin folder>
      --hashes <admin folder>/hashes.json --config <copy of gemini-room-config.json>
      --up-config <copy of gemini-room-up-config.json>
  --preflight [--job <id>] runs every read check, prints one line per check and changes nothing.
Unpacking and the gate run later with normal rights: gemini_room_unpack.py --job <id> --disk-dir <admin disks>.
"""
from __future__ import annotations

import argparse
import functools
import ipaddress
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))

import gemini_room_common as common  # noqa: E402

UP_SCHEMA = "gemini-room-up-1"
UP_CONFIG_SCHEMA = "gemini-room-up-config-1"
HASHES_SCHEMA = "gemini-room-hashes-1"
AUTO = "auto"

POWERSHELL_EXE = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
PS_CWD = r"C:\Windows\System32"
CREATE_NO_WINDOW = 0x08000000
ADMIN_ROOTS = ("C:\\Program Files\\", "C:\\ProgramData\\")
PYTHON_NAMES = ("python.exe", "pythonw.exe")

KST_OFFSET = timedelta(hours=9)
MIB = 1024 * 1024
STOP_CONFIRM_SECONDS = 120
STOP_POLL_SECONDS = 10
WAIT_EXTRA_MINUTES = 5

NAME_RE = re.compile(r"^[A-Za-z0-9 ._-]{1,64}$")
SWITCH_RE = re.compile(r"^[A-Za-z0-9 ()._-]{1,64}$")
DISK_PATH_RE = re.compile(r"^[A-Za-z]:\\[A-Za-z0-9 ._()~\\-]{1,200}$")
IPV4_RE = re.compile(r"^[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}$")
HHMM_RE = re.compile(r"^([01][0-9]|2[0-3]):[0-5][0-9]$")
RUN_ID_RE = re.compile(r"^[0-9a-f]{32}$")
UTC_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$")
PRIVATE_NETS = tuple(ipaddress.ip_network(net) for net in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))
COMPUTER_NAME_RE = re.compile(r"^[A-Za-z0-9_-]{1,15}$")

UP_INT_KEYS = ("min_free_mb", "vm_max_memory_mb", "poll_seconds", "window_margin_minutes", "stale_extra_minutes",
               "pack_max_age_minutes", "pack_json_max_bytes")
UP_KEYS = frozenset(("schema", "windows_kst", "switch_alias", "switch_name", "acl_deny", "acl_allow",
                     "firewall_rules") + UP_INT_KEYS)
HASHES_KEYS = frozenset(("schema", "python_dir", "files"))

STATE_CODES = ("VM_COUNT", "VM_NOT_OFF", "ENHANCED_SESSION_ON", "NO_CHECKPOINT", "DISK_ATTACHED", "LOW_MEMORY",
               "NET_ADAPTER", "VM_MEMORY", "AUTO_CHECKPOINT", "AUTO_START")
AFTER_RESTORE_CODES = frozenset(("VM_COUNT", "VM_NOT_OFF", "DISK_ATTACHED", "NET_ADAPTER", "VM_MEMORY",
                                 "AUTO_CHECKPOINT", "AUTO_START"))
ACL_COLUMNS = ("Direction", "Action", "LocalIPAddress", "RemoteIPAddress", "LocalPort", "RemotePort", "Protocol",
               "Weight", "Stateful")

# ---------------------------------------------------------------- fixed command texts
# Every value is checked by build() before .format(); strings go inside single quotes (the checks bar quotes).
# Read templates turn enum values into [string], wrap every list in @(...) and end with ConvertTo-Json.

PS_HEAD = "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; $ErrorActionPreference = 'Stop'; "
JSON_TAIL = "; $o | ConvertTo-Json -Compress -Depth 4"
DISK_COLUMNS = ("Path, @{{n='ControllerType';e={{[string]$_.ControllerType}}}}, ControllerNumber, "
                "ControllerLocation")
ONE_VM = "$v = @(Get-VM | Where-Object {{ $_.Name -eq '{vm}' }}); "

PS = {
    "state": PS_HEAD + ONE_VM + (
        "$o = @{{ vm = @($v | Select-Object Name, @{{n='State';e={{[string]$_.State}}}}, MemoryMaximum, "
        "DynamicMemoryEnabled, AutomaticCheckpointsEnabled, @{{n='CheckpointType';e={{[string]$_.CheckpointType}}}}, "
        "@{{n='AutomaticStartAction';e={{[string]$_.AutomaticStartAction}}}}); "
        "vmhost = @(Get-VMHost | Select-Object EnableEnhancedSessionMode); "
        "snap = @($v | ForEach-Object {{ Get-VMSnapshot -VM $_ }} | Select-Object Name, "
        "@{{n='SnapshotType';e={{[string]$_.SnapshotType}}}}); "
        "hdd = @($v | ForEach-Object {{ Get-VMHardDiskDrive -VM $_ }} | Select-Object " + DISK_COLUMNS + "); "
        "nic = @($v | ForEach-Object {{ Get-VMNetworkAdapter -VM $_ }} | Select-Object Name, SwitchName); "
        "mem = @(Get-CimInstance -ClassName Win32_OperatingSystem | Select-Object FreePhysicalMemory) }}"
    ) + JSON_TAIL,
    "gateway": PS_HEAD + (
        "$o = @{{ gw = @(Get-NetIPAddress -InterfaceAlias '{alias}' -AddressFamily IPv4 | "
        "Select-Object IPAddress, PrefixLength) }}"
    ) + JSON_TAIL,
    "firewall": PS_HEAD + (
        "$n = @({names}); $o = @{{ fw = @(Get-NetFirewallRule | Where-Object {{ $n -contains $_.DisplayName }} | "
        "ForEach-Object {{ $r = $_; @{{ DisplayName = [string]$r.DisplayName; Enabled = [string]$r.Enabled; "
        "Action = [string]$r.Action; Direction = [string]$r.Direction; "
        "Alias = @($r | Get-NetFirewallInterfaceFilter | ForEach-Object {{ $_.InterfaceAlias }}) }} }}) }}"
    ) + JSON_TAIL,
    "restore": PS_HEAD + "Restore-VMCheckpoint -VMName '{vm}' -Name '{cp}' -Confirm:$false",
    "acl_reset": PS_HEAD + (
        "Get-VMNetworkAdapterExtendedAcl -VMName '{vm}' | Where-Object {{ $_.Weight -eq {w_dns} -or "
        "$_.Weight -eq {w_dhcp} }} | Remove-VMNetworkAdapterExtendedAcl; "
        "Add-VMNetworkAdapterExtendedAcl -VMName '{vm}' -Action Allow -Direction Outbound -RemoteIPAddress '{gw}' "
        "-RemotePort {p_dns} -Protocol UDP -Weight {w_dns}; "
        "Add-VMNetworkAdapterExtendedAcl -VMName '{vm}' -Action Allow -Direction Outbound -RemoteIPAddress '{gw}' "
        "-RemotePort {p_dhcp} -Protocol UDP -Weight {w_dhcp}"
    ),
    "acl_read": PS_HEAD + (
        "$o = @{{ acl = @(Get-VMNetworkAdapterExtendedAcl -VMName '{vm}' | Select-Object "
        "@{{n='Direction';e={{[string]$_.Direction}}}}, @{{n='Action';e={{[string]$_.Action}}}}, "
        "@{{n='LocalIPAddress';e={{[string]$_.LocalIPAddress}}}}, "
        "@{{n='RemoteIPAddress';e={{[string]$_.RemoteIPAddress}}}}, "
        "@{{n='LocalPort';e={{[string]$_.LocalPort}}}}, @{{n='RemotePort';e={{[string]$_.RemotePort}}}}, "
        "@{{n='Protocol';e={{[string]$_.Protocol}}}}, Weight, Stateful) }}"
    ) + JSON_TAIL,
    "attach": PS_HEAD + (
        "Add-VMHardDiskDrive -VMName '{vm}' -ControllerType SCSI -Path '{in_path}'; "
        "Add-VMHardDiskDrive -VMName '{vm}' -ControllerType SCSI -Path '{out_path}'"
    ),
    "start": PS_HEAD + "Start-VM -Name '{vm}'",
    "stop": PS_HEAD + "Stop-VM -Name '{vm}' -TurnOff -Force",
    "detach": PS_HEAD + (
        "Get-VMHardDiskDrive -VMName '{vm}' | Where-Object {{ $_.Path -eq '{in_path}' -or "
        "$_.Path -eq '{out_path}' }} | Remove-VMHardDiskDrive"
    ),
    "disks": PS_HEAD + ONE_VM + (
        "$o = @{{ hdd = @($v | ForEach-Object {{ Get-VMHardDiskDrive -VM $_ }} | Select-Object " + DISK_COLUMNS
        + ") }}"
    ) + JSON_TAIL,
}
CHANGE_TEMPLATES = ("restore", "acl_reset", "attach", "start", "stop", "detach")


class Abort(Exception):
    """A check failed. .code is the short outcome code (without the ABORT: prefix)."""

    def __init__(self, code: str, detail=None):
        super().__init__(code)
        self.code = code
        self.detail = detail


# ---------------------------------------------------------------- small helpers

def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _stamp(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_utc(text):
    if not isinstance(text, str) or not UTC_RE.fullmatch(text):
        return None
    try:
        return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _int_ok(value) -> bool:
    return _is_int(value) and value > 0


def _minutes(text: str) -> int:
    hours, minutes = text.split(":")
    return int(hours) * 60 + int(minutes)


def _norm_path(path: str) -> str:
    return os.path.normcase(os.path.normpath(path))


def _is_admin() -> bool:
    try:
        import ctypes
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def private_ipv4(value) -> bool:
    """Dotted IPv4 text inside 10/8, 172.16/12 or 192.168/16."""
    if not isinstance(value, str) or not IPV4_RE.fullmatch(value):
        return False
    try:
        address = ipaddress.IPv4Address(value)
    except ValueError:
        return False
    return any(address in net for net in PRIVATE_NETS)


def check_admin_root(path, roots=ADMIN_ROOTS) -> bool:
    """True when path is an absolute drive path strictly below one of the roots, without . or .. parts."""
    if not isinstance(path, str) or not re.match(r"^[A-Za-z]:[\\/]", path) or "\n" in path:
        return False
    if any(part in (".", "..") for part in re.split(r"[\\/]", path)):
        return False
    folded = _norm_path(path)
    for root in roots:
        base = _norm_path(root).rstrip("\\/") + os.sep
        if folded.startswith(base) and len(folded) > len(base):
            return True
    return False


def _api_computer_name():
    import ctypes
    buf = ctypes.create_unicode_buffer(32)
    size = ctypes.c_ulong(len(buf))
    # 4 = ComputerNamePhysicalNetBIOS: the local name, not a cluster name from _CLUSTER_NETWORK_NAME_.
    if not ctypes.windll.kernel32.GetComputerNameExW(4, buf, ctypes.byref(size)):
        return None
    return buf.value


def computer_name(api=_api_computer_name):
    """NetBIOS name of this computer from the Windows API (GetComputerNameExW), never from the parent environment.
    None when the API is missing or fails, or when the name is outside COMPUTER_NAME_RE."""
    try:
        name = api()
    except Exception:
        return None
    if isinstance(name, str) and COMPUTER_NAME_RE.fullmatch(name):
        return name
    return None


def child_env(admin_dir) -> dict:
    """Fixed environment of the PowerShell child. Nothing is copied from the parent environment.
    COMPUTERNAME comes from computer_name(): without it the Hyper-V cmdlets stop with "Value cannot be null.
    Parameter name: name" (preflight 2026-12-14 23:31 KST). With no valid name the key is left out and the
    Hyper-V reads fail closed (PS_OUTPUT)."""
    tmp = os.path.join(str(admin_dir), "tmp")
    env = {
        "SystemRoot": "C:\\Windows",
        "windir": "C:\\Windows",
        "SystemDrive": "C:",
        "ComSpec": "C:\\Windows\\System32\\cmd.exe",
        "PATH": "C:\\Windows\\System32;C:\\Windows;C:\\Windows\\System32\\WindowsPowerShell\\v1.0",
        "PATHEXT": ".COM;.EXE;.BAT;.CMD",
        "PSModulePath": "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\Modules",
        "ProgramData": "C:\\ProgramData",
        "ALLUSERSPROFILE": "C:\\ProgramData",
        "ProgramFiles": "C:\\Program Files",
        "ProgramFiles(x86)": "C:\\Program Files (x86)",
        "PROCESSOR_ARCHITECTURE": "AMD64",
        "TEMP": tmp,
        "TMP": tmp,
        "LOCALAPPDATA": tmp,
        "APPDATA": tmp,
        "USERPROFILE": tmp,
    }
    name = computer_name()
    if name is not None:
        env["COMPUTERNAME"] = name
    return env


def decode_output(data):
    """UTF-8 text of the child stdout (a leading BOM is dropped); None when it does not decode."""
    if not isinstance(data, (bytes, bytearray)):
        return None
    if data.startswith(b"\xef\xbb\xbf"):
        data = data[3:]
    try:
        return bytes(data).decode("utf-8")
    except UnicodeDecodeError:
        return None


def run_ps(name, script, env, timeout=120):
    """The only runner: one PowerShell child per fixed template. Returns (rc, stdout text or None)."""
    try:
        proc = subprocess.run([POWERSHELL_EXE, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
                               "-Command", script], capture_output=True, timeout=timeout, cwd=PS_CWD, env=env,
                              creationflags=CREATE_NO_WINDOW)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return -1, None
    return proc.returncode, decode_output(proc.stdout)


def build(name, **values) -> str:
    """Command text of one named template. Every value is checked first; a bad value raises ValueError."""
    if name not in PS:
        raise ValueError("template")
    checked = {}
    for key, value in values.items():
        if key in ("vm", "cp"):
            ok = isinstance(value, str) and NAME_RE.fullmatch(value) is not None
        elif key == "alias":
            ok = isinstance(value, str) and SWITCH_RE.fullmatch(value) is not None
        elif key in ("in_path", "out_path"):
            ok = isinstance(value, str) and DISK_PATH_RE.fullmatch(value) is not None
        elif key == "gw":
            ok = private_ipv4(value)
        elif key in ("p_dns", "p_dhcp", "w_dns", "w_dhcp"):
            ok = _int_ok(value)
        elif key == "names":
            ok = (isinstance(value, (list, tuple)) and len(value) > 0
                  and all(isinstance(item, str) and SWITCH_RE.fullmatch(item) for item in value))
            if ok:
                value = ", ".join("'%s'" % item for item in value)
        else:
            ok = False
        if not ok:
            raise ValueError("template value %s" % key)
        checked[key] = value
    return PS[name].format(**checked)


# ---------------------------------------------------------------- configs

def validate_up_config(ucfg) -> None:
    """Launcher config check. Any problem raises ValueError."""
    if not isinstance(ucfg, dict):
        raise ValueError("up config is not an object")
    if set(ucfg) != UP_KEYS:
        raise ValueError("up config keys differ")
    if ucfg["schema"] != UP_CONFIG_SCHEMA:
        raise ValueError("up config schema")
    windows = ucfg["windows_kst"]
    if not isinstance(windows, list) or not windows:
        raise ValueError("up config windows_kst")
    for item in windows:
        if (not isinstance(item, list) or len(item) != 2
                or not all(isinstance(text, str) and HHMM_RE.fullmatch(text) for text in item)):
            raise ValueError("up config windows_kst")
        if _minutes(item[0]) >= _minutes(item[1]):
            raise ValueError("up config windows_kst order")
    for key in UP_INT_KEYS:
        if not _int_ok(ucfg[key]):
            raise ValueError("up config %s" % key)
    for key in ("switch_alias", "switch_name"):
        if not isinstance(ucfg[key], str) or not SWITCH_RE.fullmatch(ucfg[key]):
            raise ValueError("up config %s" % key)
    rules = ucfg["firewall_rules"]
    if (not isinstance(rules, list) or not rules or len(set(map(str, rules))) != len(rules)
            or not all(isinstance(rule, str) and SWITCH_RE.fullmatch(rule) for rule in rules)):
        raise ValueError("up config firewall_rules")
    weights = []
    deny = ucfg["acl_deny"]
    if not isinstance(deny, list) or not deny:
        raise ValueError("up config acl_deny")
    for item in deny:
        if not isinstance(item, list) or len(item) != 2 or not isinstance(item[0], str) or not _int_ok(item[1]):
            raise ValueError("up config acl_deny")
        try:
            ipaddress.ip_network(item[0], strict=True)
        except ValueError:
            raise ValueError("up config acl_deny address") from None
        weights.append(item[1])
    allow = ucfg["acl_allow"]
    if not isinstance(allow, dict) or set(allow) != {"dns", "dhcp"}:
        raise ValueError("up config acl_allow")
    for key in ("dns", "dhcp"):
        item = allow[key]
        if not isinstance(item, list) or len(item) != 2 or not _int_ok(item[0]) or not _int_ok(item[1]):
            raise ValueError("up config acl_allow")
        if item[0] > 65535:
            raise ValueError("up config acl_allow port")
        weights.append(item[1])
    if len(set(weights)) != len(weights):
        raise ValueError("up config acl weights repeat")


def load_start(args, executable, roots=ADMIN_ROOTS):
    """Step 0: arguments, python place and file hashes. Returns (cfg, ucfg). Any problem raises Abort('HASH')."""
    if not os.path.isabs(str(args.repo)) or not check_admin_root(str(args.admin_dir), roots):
        raise Abort("HASH")
    try:
        hashes = json.loads(Path(args.hashes).read_bytes().decode("utf-8"))
    except (OSError, UnicodeDecodeError, ValueError):
        raise Abort("HASH") from None
    if (not isinstance(hashes, dict) or set(hashes) != HASHES_KEYS or hashes["schema"] != HASHES_SCHEMA
            or not isinstance(hashes["files"], dict) or not isinstance(hashes["python_dir"], str)
            or not hashes["python_dir"]):
        raise Abort("HASH")
    exe = str(executable or "")
    if (os.path.normcase(os.path.dirname(exe)) != os.path.normcase(hashes["python_dir"])
            or os.path.basename(exe).lower() not in PYTHON_NAMES):
        raise Abort("HASH")
    blobs = []
    for path in (os.path.abspath(__file__), os.path.abspath(common.__file__), args.config, args.up_config):
        try:
            data = Path(path).read_bytes()
        except OSError:
            raise Abort("HASH") from None
        expected = hashes["files"].get(Path(path).name)
        if not isinstance(expected, str) or not common.HEX64_RE.fullmatch(expected):
            raise Abort("HASH")
        if common.sha256_hex(data) != expected:
            raise Abort("HASH")
        blobs.append(data)
    try:
        cfg = json.loads(blobs[2].decode("utf-8"))
        common.validate_config(cfg)
        ucfg = json.loads(blobs[3].decode("utf-8"))
        validate_up_config(ucfg)
    except (UnicodeDecodeError, ValueError):
        raise Abort("HASH") from None
    return cfg, ucfg


# ---------------------------------------------------------------- reading PowerShell answers

def parse_ps_json(text) -> dict:
    if text is None:
        raise Abort("PS_OUTPUT")
    try:
        data = json.loads(text)
    except ValueError:
        raise Abort("PS_OUTPUT") from None
    if not isinstance(data, dict):
        raise Abort("PS_OUTPUT")
    return data


def as_list(value) -> list:
    """A JSON list, or the Windows PowerShell 5.1 wrapped form {"value": [...], "Count": n}."""
    if isinstance(value, list):
        return value
    if (isinstance(value, dict) and set(value) == {"value", "Count"} and isinstance(value["value"], list)
            and _is_int(value["Count"]) and value["Count"] == len(value["value"])):
        return value["value"]
    raise Abort("PS_OUTPUT")


def rows(data, key) -> list:
    items = as_list(data.get(key))
    if not all(isinstance(item, dict) for item in items):
        raise Abort("PS_OUTPUT")
    return items


def disks_clean(hdds, admin_paths) -> bool:
    """Exactly one disk, the system disk at SCSI 0/0, and none of the admin disks."""
    if len(hdds) != 1:
        return False
    disk = hdds[0]
    if disk.get("ControllerType") != "SCSI":
        return False
    if not (_is_int(disk.get("ControllerNumber")) and disk["ControllerNumber"] == 0):
        return False
    if not (_is_int(disk.get("ControllerLocation")) and disk["ControllerLocation"] == 0):
        return False
    path = disk.get("Path")
    if not isinstance(path, str) or not path:
        return False
    return _norm_path(path) not in {_norm_path(item) for item in admin_paths}


def state_checks(data, cfg, ucfg, admin_paths):
    """[(code, ok)] in check order and the free memory in MB. A bad answer shape raises Abort('PS_OUTPUT')."""
    vms = rows(data, "vm")
    hosts = rows(data, "vmhost")
    snaps = rows(data, "snap")
    hdds = rows(data, "hdd")
    nics = rows(data, "nic")
    mems = rows(data, "mem")
    free_kb = mems[0].get("FreePhysicalMemory") if len(mems) == 1 else None
    if not _is_int(free_kb) or free_kb < 0:
        raise Abort("PS_OUTPUT")
    one = vms[0] if len(vms) == 1 else {}
    mem_max = one.get("MemoryMaximum")
    checks = [
        ("VM_COUNT", len(vms) == 1),
        ("VM_NOT_OFF", one.get("State") == "Off"),
        ("ENHANCED_SESSION_ON", len(hosts) == 1 and hosts[0].get("EnableEnhancedSessionMode") is False),
        ("NO_CHECKPOINT", sum(1 for snap in snaps if snap.get("Name") == cfg["checkpoint"]) == 1),
        ("DISK_ATTACHED", disks_clean(hdds, admin_paths)),
        ("LOW_MEMORY", free_kb / 1024 >= ucfg["min_free_mb"]),
        ("NET_ADAPTER", len(nics) == 1 and nics[0].get("SwitchName") == ucfg["switch_name"]),
        ("VM_MEMORY", _is_int(mem_max) and 0 < mem_max <= ucfg["vm_max_memory_mb"] * MIB),
        ("AUTO_CHECKPOINT", one.get("AutomaticCheckpointsEnabled") is False),
        ("AUTO_START", one.get("AutomaticStartAction") == "Nothing"),
    ]
    return checks, free_kb // 1024


def gateway_from(data):
    """The one private IPv4 address of the host switch, or None."""
    items = rows(data, "gw")
    if len(items) != 1:
        return None
    address = items[0].get("IPAddress")
    return address if private_ipv4(address) else None


def firewall_ok(data, ucfg) -> bool:
    items = rows(data, "fw")
    for name in ucfg["firewall_rules"]:
        hits = [item for item in items if item.get("DisplayName") == name]
        if len(hits) != 1:
            return False
        rule = hits[0]
        if rule.get("Enabled") != "True" or rule.get("Action") != "Block" or rule.get("Direction") != "Inbound":
            return False
        if as_list(rule.get("Alias")) != [ucfg["switch_alias"]]:
            return False
    return True


def _norm_addr(value):
    if value == "ANY":
        return "ANY"
    if not isinstance(value, str):
        return None
    try:
        return str(ipaddress.ip_network(value, strict=True))
    except ValueError:
        return "?" + value[:64]


def _text(value):
    return value[:64] if isinstance(value, str) else None


def acl_rows(data) -> list:
    """The ACL table as 9-column tuples: addresses normalized by ipaddress, ports kept as text."""
    out = []
    for item in rows(data, "acl"):
        weight = item.get("Weight")
        stateful = item.get("Stateful")
        out.append((_text(item.get("Direction")), _text(item.get("Action")), _norm_addr(item.get("LocalIPAddress")),
                    _norm_addr(item.get("RemoteIPAddress")), _text(item.get("LocalPort")),
                    _text(item.get("RemotePort")), _text(item.get("Protocol")),
                    weight if _is_int(weight) else None, stateful if isinstance(stateful, bool) else None))
    return out


def expected_deny(ucfg) -> set:
    return {("Outbound", "Deny", "ANY", _norm_addr(cidr), "ANY", "ANY", "ANY", weight, False)
            for cidr, weight in ucfg["acl_deny"]}


def expected_acl(ucfg, gateway) -> set:
    table = expected_deny(ucfg)
    for key in ("dns", "dhcp"):
        port, weight = ucfg["acl_allow"][key]
        table.add(("Outbound", "Allow", "ANY", _norm_addr(gateway), "ANY", str(port), "UDP", weight, False))
    return table


def acl_matches(table, ucfg, gateway) -> bool:
    """Exactly len(acl_deny) + 2 rows (8 with the approved config) and the same set of 9-column rows."""
    want = expected_acl(ucfg, gateway)
    return len(table) == len(ucfg["acl_deny"]) + 2 and len(set(table)) == len(table) and set(table) == want


# ---------------------------------------------------------------- user side (read only)

def read_pack(repo_root, cfg, ucfg, job_id) -> dict:
    """The fields used from the user pack.json. A problem raises Abort('NOT_PACKED', <field name>)."""
    path = common.record_dir(repo_root, cfg, job_id) / "pack.json"
    limit = ucfg["pack_json_max_bytes"]
    try:
        with open(path, "rb") as handle:
            raw = handle.read(limit + 1)
    except OSError:
        raise Abort("NOT_PACKED", "missing") from None
    if len(raw) > limit:
        raise Abort("NOT_PACKED", "size")
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        raise Abort("NOT_PACKED", "json") from None
    if not isinstance(data, dict):
        raise Abort("NOT_PACKED", "json")
    if data.get("dry_run") is not False:
        raise Abort("NOT_PACKED", "dry_run")
    if data.get("job_id") != job_id:
        raise Abort("NOT_PACKED", "job_id")
    run_id = data.get("run_id")
    if not isinstance(run_id, str) or not RUN_ID_RE.fullmatch(run_id):
        raise Abort("NOT_PACKED", "run_id")
    created = _parse_utc(data.get("created_utc"))
    if created is None:
        raise Abort("NOT_PACKED", "created_utc")
    in_sha = data.get("in_payload_sha256")
    if not isinstance(in_sha, str) or not common.HEX64_RE.fullmatch(in_sha):
        raise Abort("NOT_PACKED", "in_payload_sha256")
    return {"run_id": run_id, "created": created, "in_sha": in_sha}


def pack_stale(pack, now_utc, ucfg) -> bool:
    created = pack["created"]
    return created > now_utc or now_utc - created > timedelta(minutes=ucfg["pack_max_age_minutes"])


def in_time_window(now_utc, ucfg, max_minutes) -> bool:
    """KST = UTC+9 fixed. Inside one window and now + max_minutes + margin still before that window's end."""
    kst = now_utc + KST_OFFSET
    now_min = kst.hour * 60 + kst.minute + (kst.second + kst.microsecond / 1e6) / 60.0
    need = max_minutes + ucfg["window_margin_minutes"]
    return any(_minutes(start) <= now_min and now_min + need <= _minutes(end) for start, end in ucfg["windows_kst"])


def admin_records(admin_dir) -> Path:
    return Path(admin_dir) / "records"


def admin_disk_paths(cfg, admin_dir):
    """(in, out) disk paths inside the admin folder; a path the template check would refuse raises DISK:PATH."""
    in_path, out_path = common.disk_paths(cfg, os.path.join(str(admin_dir), "disks"))
    paths = (str(in_path), str(out_path))
    if not all(DISK_PATH_RE.fullmatch(path) for path in paths):
        raise Abort("DISK:PATH")
    return paths


def _has_admin_record(admin_dir, job_id) -> bool:
    folder = admin_records(admin_dir) / job_id
    if (folder / "up.json").exists():
        return True
    try:
        return any(item.name.startswith("up-abort-") for item in folder.iterdir())
    except OSError:
        return False


def pick_job(repo_root, admin_dir, cfg, ucfg, now_utc):
    """--job auto: the newest packed, not dry-run, not yet run and not stale job, or None."""
    base = Path(repo_root).joinpath(*cfg["record_root"].split("/"))
    try:
        names = sorted(item.name for item in base.iterdir() if item.is_dir())
    except OSError:
        return None
    best = None
    for name in names:
        if name == AUTO or not common.JOB_ID_RE.fullmatch(name) or _has_admin_record(admin_dir, name):
            continue
        try:
            pack = read_pack(repo_root, cfg, ucfg, name)
        except Abort:
            continue
        if pack_stale(pack, now_utc, ucfg):
            continue
        key = (pack["created"], name)
        if best is None or key > best[0]:
            best = (key, name)
    return best[1] if best else None


def stale_records(admin_dir, cfg, ucfg, now_utc) -> list:
    """[(path, record)] of admin up.json files without ended_utc older than max_minutes + stale_extra_minutes."""
    limit = timedelta(minutes=cfg["max_minutes"] + ucfg["stale_extra_minutes"])
    try:
        folders = sorted(item for item in admin_records(admin_dir).iterdir() if item.is_dir())
    except OSError:
        return []
    found = []
    for folder in folders:
        path = folder / "up.json"
        try:
            record = common.read_json(path)
        except (OSError, ValueError):
            continue
        if not isinstance(record, dict) or record.get("ended_utc"):
            continue
        started = _parse_utc(record.get("started_utc"))
        if started is not None and now_utc - started <= limit:
            continue
        found.append((path, record))
    return found


# ---------------------------------------------------------------- one run

class _Run:
    def __init__(self, repo_root, admin_dir, cfg, ucfg, admin_paths, ps, now, sleep):
        self.repo_root = repo_root
        self.admin_dir = admin_dir
        self.cfg = cfg
        self.ucfg = ucfg
        self.admin_paths = admin_paths
        self.ps = ps
        self.now = now
        self.sleep = sleep
        self.vm = cfg["vm_name"]
        self.steps = []
        self.job_id = None
        self.run_id = None
        self.started = None
        self.gateway = None
        self.acl_after = None
        self.free_mb = None
        self.phase = "check"

    # -- runner
    def call(self, name, **values):
        script = build(name, **values)
        begin = self.now()
        rc = None
        text = None
        try:
            rc, text = self.ps(name, script)
            return rc, text
        finally:
            self.steps.append({"name": name, "rc": rc, "ok": rc == 0 and text is not None,
                               "seconds": round((self.now() - begin).total_seconds(), 3)})

    def read(self, name, rc_code, **values) -> dict:
        rc, text = self.call(name, **values)
        if rc != 0:
            raise Abort(rc_code)
        return parse_ps_json(text)

    def disk_args(self):
        return {"vm": self.vm, "in_path": self.admin_paths[0], "out_path": self.admin_paths[1]}

    # -- room state helpers (stop and detach)
    def vm_state(self):
        """State text of the one room, or None when the read failed (counted as still running)."""
        try:
            rc, text = self.call("state", vm=self.vm)
            if rc != 0:
                return None
            vms = rows(parse_ps_json(text), "vm")
        except Exception:
            return None
        if len(vms) != 1 or not isinstance(vms[0].get("State"), str):
            return None
        return vms[0]["State"]

    def stop_and_confirm(self) -> bool:
        """The one stop template, then wait up to 2 minutes for Off."""
        begin = self.now()
        self.call("stop", vm=self.vm)
        while True:
            if self.vm_state() == "Off":
                return True
            if (self.now() - begin).total_seconds() >= STOP_CONFIRM_SECONDS:
                return False
            self.sleep(STOP_POLL_SECONDS)

    def ensure_off(self) -> bool:
        if self.vm_state() == "Off":
            return True
        return self.stop_and_confirm()

    def detach_and_verify(self) -> bool:
        """Detach both admin disks and read the attached disks again: True only when neither is left."""
        try:
            self.call("detach", **self.disk_args())
            rc, text = self.call("disks", vm=self.vm)
            if rc != 0:
                return False
            hdds = rows(parse_ps_json(text), "hdd")
        except Exception:
            return False
        admin = {_norm_path(path) for path in self.admin_paths}
        for disk in hdds:
            path = disk.get("Path")
            if not isinstance(path, str) or _norm_path(path) in admin:
                return False
        return True

    def off_then_detach(self, outcome: str) -> str:
        """After start: never detach from a running room."""
        try:
            if not self.ensure_off():
                return "ABORT:STOP_FAILED"
        except Exception:
            return "ABORT:STOP_FAILED"
        return outcome if self.detach_and_verify() else "DETACH_FAILED"

    # -- records (admin folder only)
    def record_dir(self) -> Path:
        folder = admin_records(self.admin_dir) / self.job_id
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    def record(self, outcome, ended=True, detail=None) -> dict:
        data = {"schema": UP_SCHEMA, "job_id": self.job_id, "run_id": self.run_id,
                "started_utc": _stamp(self.started), "outcome": outcome, "steps": list(self.steps),
                "gateway": self.gateway, "acl_after": self.acl_after, "free_mb_before": self.free_mb}
        if ended:
            data["ended_utc"] = _stamp(self.now())
        if detail is not None:
            data["detail"] = detail
        return data

    def write_abort(self, stop: Abort) -> str:
        outcome = "ABORT:" + stop.code
        folder = self.record_dir()
        base = "up-abort-" + self.now().strftime("%Y%m%dT%H%M%SZ")
        for number in range(1, 100):
            name = base + (".json" if number == 1 else "-%d.json" % number)
            try:
                common.write_json(folder / name, self.record(outcome, detail=stop.detail), exclusive=True)
                break
            except FileExistsError:
                continue
        return outcome

    # -- steps 2 to 7 (checks, nothing changes)
    def checks(self):
        cfg, ucfg = self.cfg, self.ucfg
        pack = read_pack(self.repo_root, cfg, ucfg, self.job_id)
        self.run_id = pack["run_id"]
        if (admin_records(self.admin_dir) / self.job_id / "up.json").exists():
            raise Abort("ALREADY_RUN")
        if pack_stale(pack, self.now(), ucfg):
            raise Abort("PACK_STALE")
        if not in_time_window(self.now(), ucfg, cfg["max_minutes"]):
            raise Abort("TIME_WINDOW")
        user_in, _user_out = common.disk_paths(cfg)
        user_bytes = _disk_step(lambda: common.read_payload(user_in, cfg["in_bytes"]))
        if common.sha256_hex(user_bytes) != pack["in_sha"]:
            raise Abort("IN_DISK_CHANGED")
        _disk_step(lambda: common.vhdx_payload_range(self.admin_paths[0], cfg["in_bytes"]))
        _disk_step(lambda: common.vhdx_payload_range(self.admin_paths[1], cfg["out_bytes"]))
        found, free_mb = state_checks(self.read("state", "PS_OUTPUT", vm=self.vm), cfg, ucfg, self.admin_paths)
        self.free_mb = free_mb
        for code, ok in found:
            if not ok:
                raise Abort(code)
        gateway = gateway_from(self.read("gateway", "GATEWAY", alias=ucfg["switch_alias"]))
        if gateway is None:
            raise Abort("GATEWAY")
        self.gateway = gateway
        if not firewall_ok(self.read("firewall", "FIREWALL", names=ucfg["firewall_rules"]), ucfg):
            raise Abort("FIREWALL")
        return pack, user_bytes

    # -- step 10-1 (stage into the admin disks)
    def stage(self, pack, user_bytes) -> None:
        cfg = self.cfg
        begin = self.now()
        ok = False
        try:
            if common.sha256_hex(user_bytes) != pack["in_sha"]:
                raise Abort("STAGE")
            common.write_payload(self.admin_paths[0], cfg["in_bytes"], user_bytes)
            again = common.read_payload(self.admin_paths[0], cfg["in_bytes"])
            if common.sha256_hex(again) != pack["in_sha"]:
                raise Abort("STAGE")
            common.zero_payload(self.admin_paths[1], cfg["out_bytes"])
            out = common.read_payload(self.admin_paths[1], cfg["out_bytes"])
            if len(out) != cfg["out_bytes"] or out.strip(b"\x00"):
                raise Abort("STAGE")
            ok = True
        except (common.VhdxError, OSError, ValueError, TypeError):
            raise Abort("STAGE") from None
        finally:
            self.steps.append({"name": "stage", "rc": 0 if ok else 1, "ok": ok,
                               "seconds": round((self.now() - begin).total_seconds(), 3)})

    # -- steps 8 to 14 (change)
    def change(self, pack, user_bytes) -> str:
        cfg, ucfg = self.cfg, self.ucfg
        rc, _text = self.call("restore", vm=self.vm, cp=cfg["checkpoint"])
        if rc != 0:
            raise Abort("RESTORE")
        found, _free = state_checks(self.read("state", "AFTER_RESTORE", vm=self.vm), cfg, ucfg, self.admin_paths)
        if any(not ok for code, ok in found if code in AFTER_RESTORE_CODES):
            raise Abort("AFTER_RESTORE")
        dns, dhcp = ucfg["acl_allow"]["dns"], ucfg["acl_allow"]["dhcp"]
        rc, _text = self.call("acl_reset", vm=self.vm, gw=self.gateway, p_dns=dns[0], w_dns=dns[1],
                              p_dhcp=dhcp[0], w_dhcp=dhcp[1])
        if rc != 0:
            raise Abort("ACL_SET")
        table = acl_rows(self.read("acl_read", "NET_MISMATCH", vm=self.vm))
        self.acl_after = [list(item) for item in table]
        if not acl_matches(table, ucfg, self.gateway):
            raise Abort("NET_MISMATCH")
        self.stage(pack, user_bytes)
        self.phase = "attached"
        rc, _text = self.call("attach", **self.disk_args())
        if rc != 0:
            raise Abort("ATTACH")
        self.phase = "started"
        rc, _text = self.call("start", vm=self.vm)
        if rc != 0:
            raise Abort("START")
        deadline = self.now() + timedelta(minutes=cfg["max_minutes"] + WAIT_EXTRA_MINUTES)
        while True:
            self.sleep(ucfg["poll_seconds"])
            if self.vm_state() == "Off":
                break
            if self.now() >= deadline:
                if not self.stop_and_confirm():
                    return "ABORT:STOP_FAILED"
                return "TIMEOUT" if self.detach_and_verify() else "DETACH_FAILED"
        return "DONE" if self.detach_and_verify() else "DETACH_FAILED"

    def fail_change(self, outcome: str) -> str:
        if self.phase == "started":
            return self.off_then_detach(outcome)
        if self.phase == "attached":
            return outcome if self.detach_and_verify() else "DETACH_FAILED"
        return outcome

    # -- step 0-1 (a run that never closed its record)
    def close_stale(self, stale) -> dict:
        try:
            outcome = "STALE_STOPPED" if self.ensure_off() else "ABORT:STOP_FAILED"
        except Exception:
            outcome = "ABORT:STOP_FAILED"
        if outcome == "STALE_STOPPED" and not self.detach_and_verify():
            outcome = "DETACH_FAILED"
        for path, record in stale:
            record = dict(record)
            record["ended_utc"] = _stamp(self.now())
            record["outcome"] = outcome
            record["steps"] = list(record.get("steps") or []) + list(self.steps)
            common.write_json(path, record)
        return {"job_id": stale[0][0].parent.name, "outcome": outcome}


def _disk_step(action):
    try:
        return action()
    except common.VhdxError as exc:
        raise Abort("DISK:" + exc.code) from None
    except FileNotFoundError:
        raise Abort("DISK:MISSING") from None
    except OSError:
        raise Abort("DISK:IO") from None


def up(repo_root, admin_dir, cfg, ucfg, job_id, ps=None, now=_utc_now, sleep=time.sleep, is_admin=_is_admin,
       roots=ADMIN_ROOTS) -> dict:
    """One launcher run. Returns {"job_id", "outcome"}; records go only under <admin_dir>/records/<job_id>/."""
    result = {"job_id": job_id, "outcome": None}
    if not isinstance(job_id, str) or not common.JOB_ID_RE.fullmatch(job_id):
        result["outcome"] = "ABORT:HASH"
        return result
    if not check_admin_root(str(admin_dir), roots):
        result["outcome"] = "ABORT:HASH"
        return result
    try:
        admin = bool(is_admin())
    except Exception:
        admin = False
    if not admin:
        result["outcome"] = "ABORT:NOT_ADMIN"
        return result
    try:
        admin_paths = admin_disk_paths(cfg, admin_dir)
    except Abort as stop:
        result["outcome"] = "ABORT:" + stop.code
        return result
    if ps is None:
        os.makedirs(os.path.join(str(admin_dir), "tmp"), exist_ok=True)
        ps = functools.partial(run_ps, env=child_env(admin_dir))
    run = _Run(repo_root, admin_dir, cfg, ucfg, admin_paths, ps, now, sleep)

    stale = stale_records(admin_dir, cfg, ucfg, now())
    if stale:
        return run.close_stale(stale)
    if job_id == AUTO:
        job_id = pick_job(repo_root, admin_dir, cfg, ucfg, now())
        if job_id is None:
            result["outcome"] = "NO_JOB"
            return result
        result["job_id"] = job_id
    run.job_id = job_id
    run.started = now()

    try:
        pack, user_bytes = run.checks()
    except Abort as stop:
        result["outcome"] = run.write_abort(stop)
        return result
    except Exception:
        result["outcome"] = run.write_abort(Abort("INTERNAL"))
        return result

    up_path = run.record_dir() / "up.json"
    try:
        common.write_json(up_path, run.record("RUNNING", ended=False), exclusive=True)
    except FileExistsError:
        result["outcome"] = run.write_abort(Abort("ALREADY_RUN"))
        return result
    run.phase = "change"
    try:
        outcome = run.change(pack, user_bytes)
    except Abort as stop:
        outcome = run.fail_change("ABORT:" + stop.code)
    except Exception:
        outcome = run.fail_change("ABORT:INTERNAL")
    common.write_json(up_path, run.record(outcome))
    result["outcome"] = outcome
    return result


# ---------------------------------------------------------------- preflight (read only)

def preflight(repo_root, admin_dir, cfg, ucfg, job_id=None, ps=None, now=_utc_now, is_admin=_is_admin,
              roots=ADMIN_ROOTS):
    """Every read check without stopping: returns (all_ok, lines). No change template, no record."""
    lines = []
    if job_id == AUTO:
        job_id = None
    if job_id is not None and (not isinstance(job_id, str) or not common.JOB_ID_RE.fullmatch(job_id)):
        return False, ["HASH fail"]
    if not check_admin_root(str(admin_dir), roots):
        return False, ["HASH fail"]
    try:
        admin = bool(is_admin())
    except Exception:
        admin = False
    if not admin:
        return False, ["NOT_ADMIN fail"]
    if ps is None:
        ps = functools.partial(run_ps, env=child_env(admin_dir))
    all_ok = True

    def line(code, ok, extra=""):
        nonlocal all_ok
        all_ok = all_ok and ok
        lines.append(("%s %s %s" % (code, "ok" if ok else "fail", extra)).rstrip())

    moment = now()
    line("TIME_WINDOW", in_time_window(moment, ucfg, cfg["max_minutes"]))
    try:
        admin_paths = admin_disk_paths(cfg, admin_dir)
        line("DISK:PATH", True)
    except Abort:
        in_path, out_path = common.disk_paths(cfg, os.path.join(str(admin_dir), "disks"))
        admin_paths = (str(in_path), str(out_path))
        line("DISK:PATH", False)
    for label, path, size in (("ADMIN_IN_DISK", admin_paths[0], cfg["in_bytes"]),
                              ("ADMIN_OUT_DISK", admin_paths[1], cfg["out_bytes"])):
        try:
            _disk_step(lambda: common.vhdx_payload_range(path, size))
            line(label, True)
        except Abort as stop:
            line(label, False, stop.code)
    if job_id is None:
        lines.append("IN_DISK_CHANGED skip")
    else:
        try:
            pack = read_pack(repo_root, cfg, ucfg, job_id)
            line("NOT_PACKED", True)
            line("ALREADY_RUN", not (admin_records(admin_dir) / job_id / "up.json").exists())
            line("PACK_STALE", not pack_stale(pack, moment, ucfg))
            user_in, _user_out = common.disk_paths(cfg)
            try:
                data = _disk_step(lambda: common.read_payload(user_in, cfg["in_bytes"]))
                line("IN_DISK_CHANGED", common.sha256_hex(data) == pack["in_sha"])
            except Abort as stop:
                line("IN_DISK_CHANGED", False, stop.code)
        except Abort as stop:
            line("NOT_PACKED", False, str(stop.detail))
    run = _Run(repo_root, admin_dir, cfg, ucfg, admin_paths, ps, now, time.sleep)
    try:
        found, free_mb = state_checks(run.read("state", "PS_OUTPUT", vm=run.vm), cfg, ucfg, admin_paths)
        for code, ok in found:
            line(code, ok)
        lines.append("free_mb=%d" % free_mb)
    except Abort as stop:
        line("STATE", False, stop.code)
        lines.append("free_mb=unknown")
    gateway = None
    try:
        gateway = gateway_from(run.read("gateway", "GATEWAY", alias=ucfg["switch_alias"]))
        line("GATEWAY", gateway is not None)
    except Abort as stop:
        line("GATEWAY", False, stop.code)
    try:
        line("FIREWALL", firewall_ok(run.read("firewall", "FIREWALL", names=ucfg["firewall_rules"]), ucfg))
    except Abort as stop:
        line("FIREWALL", False, stop.code)
    try:
        table = acl_rows(run.read("acl_read", "NET_MISMATCH", vm=run.vm))
        deny = [item for item in table if item[1] == "Deny"]
        line("ACL_DENY", len(deny) == len(ucfg["acl_deny"]) and set(deny) == expected_deny(ucfg))
        allowed = {item[3] for item in table if item[1] == "Allow"}
        stale = gateway is None or not allowed or allowed != {_norm_addr(gateway)}
        lines.append("GATEWAY_STALE %s" % ("yes" if stale else "no"))
    except Abort as stop:
        line("ACL_DENY", False, stop.code)
    return all_ok, lines


# ---------------------------------------------------------------- command line

def end_line(job_id, outcome) -> str:
    return "gemini-room-up job=%s outcome=%s" % (job_id, outcome)


def main(argv=None, ps=None, now=_utc_now, sleep=time.sleep, is_admin=_is_admin, roots=ADMIN_ROOTS,
         executable=None) -> int:
    parser = argparse.ArgumentParser(description="Start the Gemini room once (elevated task, admin copy only).")
    parser.add_argument("--job")
    parser.add_argument("--preflight", action="store_true")
    for name in ("--repo", "--admin-dir", "--hashes", "--config", "--up-config"):
        parser.add_argument(name, required=True)
    args = parser.parse_args(argv)
    if args.job is None and not args.preflight:
        parser.error("--job is required without --preflight")
    shown = args.job or "-"
    try:
        cfg, ucfg = load_start(args, sys.executable if executable is None else executable, roots)
    except Abort as stop:
        print(end_line(shown, "ABORT:" + stop.code))
        return 2
    if args.preflight:
        ok, lines = preflight(args.repo, args.admin_dir, cfg, ucfg, args.job, ps=ps, now=now, is_admin=is_admin,
                              roots=roots)
        for text in lines:
            print(text)
        print("gemini-room-up preflight job=%s outcome=%s" % (shown, "OK" if ok else "FAIL"))
        return 0 if ok else 2
    try:
        result = up(args.repo, args.admin_dir, cfg, ucfg, args.job, ps=ps, now=now, sleep=sleep,
                    is_admin=is_admin, roots=roots)
    except Exception:
        result = {"job_id": args.job, "outcome": "ABORT:INTERNAL"}
    print(end_line(result["job_id"], result["outcome"]))
    return 0 if result["outcome"] in ("DONE", "NO_JOB") else 2


if __name__ == "__main__":
    sys.exit(main())
