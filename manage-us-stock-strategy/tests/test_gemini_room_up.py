"""Gemini room launcher (groom-up): checks, change order, stop-before-detach, admin/user split, start checks.

Fake PowerShell runner, fake clock and sleep, temporary folders and synthetic fixed VHDX files only. Nothing here
starts PowerShell or Hyper-V, and nothing touches the real room, the real admin folder or the real record folder.
"""
from __future__ import annotations

import ast
import contextlib
import copy
import ctypes
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL_ROOT / "scripts"
ASSETS = SKILL_ROOT / "assets"
sys.path.insert(0, str(SCRIPTS))

import gemini_room_common as common  # noqa: E402
import gemini_room_unpack as unpackmod  # noqa: E402
import gemini_room_up as upmod  # noqa: E402
from test_gemini_room_io import make_fixed_vhdx  # noqa: E402

MIB = 1024 * 1024
UP_SOURCE = SCRIPTS / "gemini_room_up.py"
REGISTER = SCRIPTS / "register_gemini_room_task.ps1"
UP_CONFIG = ASSETS / "gemini-room-up-config.json"
ROOM_CONFIG = ASSETS / "gemini-room-config.json"
CHANGE = ("restore", "acl_reset", "attach", "start", "stop", "detach")
ALLOWED_CMDLETS = {
    "Get-VM", "Get-VMHost", "Get-VMSnapshot", "Get-VMHardDiskDrive", "Get-VMNetworkAdapter",
    "Get-VMNetworkAdapterExtendedAcl", "Get-CimInstance", "Get-NetIPAddress", "Get-NetFirewallRule",
    "Get-NetFirewallInterfaceFilter", "Restore-VMCheckpoint", "Remove-VMNetworkAdapterExtendedAcl",
    "Add-VMNetworkAdapterExtendedAcl", "Add-VMHardDiskDrive", "Remove-VMHardDiskDrive", "Start-VM", "Stop-VM",
    "Select-Object", "Where-Object", "ForEach-Object", "ConvertTo-Json",
}
EXPECTED_UP_CONFIG = {
    "schema": "gemini-room-up-config-1",
    "windows_kst": [["10:30", "12:20"], ["12:50", "13:50"], ["14:30", "16:05"], ["17:40", "19:05"],
                    ["20:00", "21:30"]],
    "min_free_mb": 3072, "vm_max_memory_mb": 2048, "switch_alias": "vEthernet (Default Switch)",
    "switch_name": "Default Switch",
    "acl_deny": [["10.0.0.0/8", 100], ["172.16.0.0/12", 101], ["192.168.0.0/16", 102], ["169.254.0.0/16", 103],
                 ["fe80::/10", 110], ["fc00::/7", 111]],
    "acl_allow": {"dns": [53, 200], "dhcp": [67, 199]},
    "firewall_rules": ["gemini-room-block-tcp", "gemini-room-block-udp"],
    "poll_seconds": 20, "window_margin_minutes": 15, "stale_extra_minutes": 30, "pack_max_age_minutes": 180,
    "pack_json_max_bytes": 65536,
}
CHILD_ENV_KEYS = {"SystemRoot", "windir", "SystemDrive", "ComSpec", "PATH", "PATHEXT", "PSModulePath", "ProgramData",
                  "ALLUSERSPROFILE", "ProgramFiles", "ProgramFiles(x86)", "PROCESSOR_ARCHITECTURE", "TEMP", "TMP",
                  "LOCALAPPDATA", "APPDATA", "USERPROFILE", "COMPUTERNAME"}
HEX64 = re.compile(r"[0-9a-f]{64}")
UTC = timezone.utc
# 2026-12-15 01:30 UTC = 10:30 KST, the start of the first window
T0 = datetime(2026, 12, 15, 1, 30, 0, tzinfo=UTC)
RUN_ID = "0123456789abcdef0123456789abcdef"
JOB = "t-job"
SYSTEM_DISK = ("C:\\ProgramData\\Microsoft\\Windows\\Virtual Hard Disks\\"
               "Ubuntu 22.04 LTS_0A1B2C3D-0000-1111-2222-333344445555.avhdx")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _path_ok(base: str) -> bool:
    return upmod.DISK_PATH_RE.fullmatch(base + "\\pf\\InvestmentV2-GeminiRoom\\disks\\out.vhdx") is not None


def ascii_tempdir() -> str:
    """A temporary folder whose path passes the launcher disk path check.

    The default temp folder first, then its 8.3 short form, then a temporary folder under the public profile
    (a user profile folder with non-ASCII letters has no short form when 8.3 names are off).
    """
    base = tempfile.mkdtemp(prefix="gru")
    if _path_ok(base):
        return base
    buffer = ctypes.create_unicode_buffer(1024)
    if ctypes.windll.kernel32.GetShortPathNameW(base, buffer, 1024) and _path_ok(buffer.value):
        return buffer.value
    shutil.rmtree(base, ignore_errors=True)
    public = os.environ.get("PUBLIC") or "C:\\Users\\Public"
    return tempfile.mkdtemp(prefix="gru", dir=public)


def acl_table(gw="192.168.160.1"):
    """The eight real ACL rows (order not by weight, ports as text, no /32 on the allow address)."""
    def row(action, remote, port, proto, weight):
        return {"Direction": "Outbound", "Action": action, "LocalIPAddress": "ANY", "RemoteIPAddress": remote,
                "LocalPort": "ANY", "RemotePort": port, "Protocol": proto, "Weight": weight, "Stateful": False,
                "IdleSessionTimeout": 0, "IsolationID": 0}
    return [row("Deny", "192.168.0.0/16", "ANY", "ANY", 102), row("Allow", gw, "53", "UDP", 200),
            row("Deny", "fc00::/7", "ANY", "ANY", 111), row("Deny", "10.0.0.0/8", "ANY", "ANY", 100),
            row("Allow", gw, "67", "UDP", 199), row("Deny", "169.254.0.0/16", "ANY", "ANY", 103),
            row("Deny", "fe80::/10", "ANY", "ANY", 110), row("Deny", "172.16.0.0/12", "ANY", "ANY", 101)]


def fw_rule(name, enabled="True", alias=("vEthernet (Default Switch)",)):
    return {"Name": "{00000000-1111-2222-3333-444444444444}", "DisplayName": name, "Enabled": enabled,
            "Action": "Block", "Direction": "Inbound", "Profile": "Any", "Alias": list(alias)}


class FakeClock:
    def __init__(self, start=T0):
        self.t = start

    def now(self):
        return self.t

    def sleep(self, seconds):
        self.t = self.t + timedelta(seconds=seconds)


class FakePS:
    """Records (name, text) and answers like the real 2026-12-14 18:56 read (Korean values as escapes)."""

    def __init__(self):
        self.calls = []
        self.running = False
        self.polls_to_off = 1          # state reads while running before the room powers itself off; None = never
        self.stop_works = True
        self.detach_works = True
        self.start_rc = 0
        self.start_runs = True         # Start-VM leaves the room running (also when rc != 0)
        self.rc = {}
        self.raise_on = {}
        self.hooks = {}
        self.attached = []
        self.vm_over = {}
        self.top_over = {}
        self.after_restore_over = {}
        self.restored = False
        self.gw = [{"IPAddress": "192.168.160.1", "PrefixLength": 20}]
        self.fw = [fw_rule("gemini-room-block-tcp"), fw_rule("gemini-room-block-udp")]
        self.acl = acl_table()
        self.state_fail = set()        # numbers of state reads (counted after start) that fail
        self._polls = 0

    def names(self):
        return [name for name, _ in self.calls]

    def state_doc(self):
        vm = {"Name": "Ubuntu 22.04 LTS", "State": "Running" if self.running else "Off",
              "MemoryMaximum": 2147483648, "DynamicMemoryEnabled": True, "AutomaticCheckpointsEnabled": False,
              "CheckpointType": "Standard", "AutomaticStartAction": "Nothing"}
        vm.update(self.vm_over)
        doc = {
            "vm": [vm],
            "vmhost": [{"EnableEnhancedSessionMode": False}],
            "snap": [{"Name": "\uc790\ub3d9 \uac80\uc0ac\uc810 - Ubuntu 22.04 LTS", "SnapshotType": "Standard"},
                     {"Name": "clean-login", "SnapshotType": "Standard"},
                     {"Name": "clean-room-v1", "SnapshotType": "Standard"}],
            "hdd": self.hdd(),
            "nic": [{"Name": "\ub124\ud2b8\uc6cc\ud06c \uc5b4\ub311\ud130", "SwitchName": "Default Switch"}],
            "mem": [{"FreePhysicalMemory": 3986452}],
        }
        doc.update(copy.deepcopy(self.top_over))
        if self.restored:
            doc.update(copy.deepcopy(self.after_restore_over))
        return doc

    def hdd(self):
        disks = [{"Path": SYSTEM_DISK, "ControllerType": "SCSI", "ControllerNumber": 0, "ControllerLocation": 0}]
        for number, path in enumerate(self.attached, start=1):
            disks.append({"Path": path, "ControllerType": "SCSI", "ControllerNumber": 0,
                          "ControllerLocation": number})
        return disks

    def __call__(self, name, script):
        self.calls.append((name, script))
        if name in self.hooks:
            self.hooks[name](self)
        if name in self.raise_on:
            effect = self.raise_on[name]
            if callable(effect) and not isinstance(effect, type):
                effect(self)
                raise RuntimeError("fake failure")
            raise effect("fake failure")
        rc = self.rc.get(name, 0)
        if name == "state":
            if self.running and self._polls_active:
                self._polls += 1
                if self._polls in self.state_fail:
                    return 1, None
                if self.polls_to_off is not None and self._polls >= self.polls_to_off:
                    self.running = False
            return rc, json.dumps(self.state_doc())
        if name == "gateway":
            return rc, json.dumps({"gw": self.gw})
        if name == "firewall":
            return rc, json.dumps({"fw": self.fw})
        if name == "acl_read":
            return rc, json.dumps({"acl": self.acl})
        if name == "disks":
            return rc, json.dumps({"hdd": self.hdd()})
        if name == "restore":
            self.restored = True
        elif name == "attach":
            self.attached = list(re.findall(r"-Path '([^']+)'", script))
        elif name == "start":
            if self.start_runs:
                self.running = True
                self._polls_active = True
            return self.start_rc, ""
        elif name == "stop":
            if self.stop_works:
                self.running = False
        elif name == "detach":
            if self.detach_works:
                self.attached = []
        return rc, ""

    _polls_active = False


class Env:
    """Temporary repo (user side), user disks, and an admin folder under a temporary root."""

    def __init__(self, admin_name="InvestmentV2-GeminiRoom"):
        self.base = Path(ascii_tempdir())
        self.repo = self.base / "repo"
        self.user_disks = self.base / "userroom" / "disks"
        self.root = self.base / "pf"
        self.admin = self.root / admin_name
        self.roots = (str(self.root) + "\\",)
        for folder in (self.repo, self.user_disks, self.admin / "disks"):
            folder.mkdir(parents=True)
        cfg = json.loads(ROOM_CONFIG.read_text(encoding="utf-8"))
        cfg["in_bytes"] = 2 * MIB
        cfg["out_bytes"] = 3 * MIB
        cfg["disk_dir"] = str(self.user_disks)
        common.validate_config(cfg)
        self.cfg = cfg
        self.ucfg = json.loads(UP_CONFIG.read_text(encoding="utf-8"))
        self.user_in = make_fixed_vhdx(self.user_disks / "in.vhdx", cfg["in_bytes"], block=MIB)
        make_fixed_vhdx(self.user_disks / "out.vhdx", cfg["out_bytes"], block=MIB)
        self.admin_in = make_fixed_vhdx(self.admin / "disks" / "in.vhdx", cfg["in_bytes"], block=MIB)
        self.admin_out = make_fixed_vhdx(self.admin / "disks" / "out.vhdx", cfg["out_bytes"], block=MIB)
        self.payload = (b"room-input-" * 4000)
        common.write_payload(self.user_in, cfg["in_bytes"], self.payload)
        self.full_payload = self.payload + bytes(cfg["in_bytes"] - len(self.payload))
        self.clock = FakeClock()
        self.ps = FakePS()

    def cleanup(self):
        shutil.rmtree(self.base, ignore_errors=True)

    def rdir(self, job=JOB):
        return common.record_dir(self.repo, self.cfg, job)

    def write_pack(self, job=JOB, created=None, **over):
        record = {"schema": "gemini-room-pack-1", "job_id": job, "run_id": RUN_ID, "kind": "doc_scan",
                  "dry_run": False, "created_utc": upmod._stamp(created or (self.clock.now() - timedelta(minutes=10))),
                  "in_payload_sha256": sha(self.full_payload), "sent": [], "dropped": [], "allow_new": []}
        record.update(over)
        folder = self.rdir(job)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "pack.json").write_text(json.dumps(record), encoding="utf-8")
        return record

    def run(self, job=JOB, is_admin=lambda: True, ps=None):
        return upmod.up(self.repo, self.admin, self.cfg, self.ucfg, job, ps=self.ps if ps is None else ps,
                        now=self.clock.now, sleep=self.clock.sleep, is_admin=is_admin, roots=self.roots)

    def admin_job_files(self, job=JOB):
        folder = self.admin / "records" / job
        return sorted(p.name for p in folder.iterdir()) if folder.is_dir() else []

    def up_record(self, job=JOB):
        return json.loads((self.admin / "records" / job / "up.json").read_text(encoding="utf-8"))

    def abort_record(self, job=JOB):
        names = [n for n in self.admin_job_files(job) if n.startswith("up-abort-")]
        return json.loads((self.admin / "records" / job / names[0]).read_text(encoding="utf-8"))

    def admin_paths(self):
        return (str(self.admin / "disks" / "in.vhdx"), str(self.admin / "disks" / "out.vhdx"))

    def tree(self, *folders):
        return sorted(str(p) for folder in folders for p in Path(folder).rglob("*"))


class Base(unittest.TestCase):
    def setUp(self):
        self.env = Env()
        self.addCleanup(self.env.cleanup)

    def assertNoChange(self):
        self.assertEqual([n for n in self.env.ps.names() if n in CHANGE], [])

    def assertCheckAbort(self, code, job=JOB):
        result = self.env.run(job)
        self.assertEqual(result["outcome"], "ABORT:" + code)
        self.assertNoChange()
        files = self.env.admin_job_files(job)
        self.assertNotIn("up.json", files)
        self.assertTrue(any(name.startswith("up-abort-") for name in files), files)
        self.assertEqual(self.env.abort_record(job)["outcome"], "ABORT:" + code)
        return result


# ---------------------------------------------------------------- normal run

class NormalRunTests(Base):
    def test_order_and_records(self):
        env = self.env
        env.write_pack()
        before = env.tree(env.repo, env.user_disks.parent)
        stage_seen = []
        env.ps.hooks["attach"] = lambda fake: stage_seen.append(
            sha(common.read_payload(env.admin_in, env.cfg["in_bytes"])))
        running_seen = []
        env.ps.hooks["restore"] = lambda fake: running_seen.append(env.up_record()["outcome"])
        result = env.run()
        self.assertEqual(result, {"job_id": JOB, "outcome": "DONE"})
        self.assertEqual(env.ps.names(), ["state", "gateway", "firewall", "restore", "state", "acl_reset",
                                          "acl_read", "attach", "start", "state", "detach", "disks"])
        self.assertEqual(stage_seen, [sha(env.full_payload)])
        self.assertEqual(running_seen, ["RUNNING"])
        record = env.up_record()
        self.assertEqual(record["outcome"], "DONE")
        self.assertEqual(record["schema"], "gemini-room-up-1")
        self.assertEqual(record["run_id"], RUN_ID)
        self.assertEqual(record["gateway"], "192.168.160.1")
        self.assertEqual(record["free_mb_before"], 3986452 // 1024)
        self.assertEqual(len(record["acl_after"]), 8)
        self.assertIn("ended_utc", record)
        self.assertIn("stage", [step["name"] for step in record["steps"]])
        self.assertEqual(env.admin_job_files(), ["up.json"])
        self.assertEqual(env.tree(env.repo, env.user_disks.parent), before)
        out = common.read_payload(env.admin_out, env.cfg["out_bytes"])
        self.assertFalse(out.strip(b"\x00"))

    def test_user_disk_path_never_in_a_template_and_no_unpack_or_gate(self):
        env = self.env
        env.write_pack()
        with mock.patch.object(unpackmod, "unpack") as unpack_fake:
            self.assertEqual(env.run()["outcome"], "DONE")
        unpack_fake.assert_not_called()
        user = str(env.user_disks)
        for _name, script in env.ps.calls:
            self.assertNotIn(user, script)
            self.assertNotIn(str(env.user_in), script)
        attach = [script for name, script in env.ps.calls if name == "attach"][0]
        self.assertIn(env.admin_paths()[0], attach)
        self.assertIn(env.admin_paths()[1], attach)
        self.assertNotIn("gemini_room_gate", sys.modules.get("gemini_room_up").__dict__)

    def test_acl_order_shuffled_and_string_ports_pass(self):
        env = self.env
        env.write_pack()
        env.ps.acl = list(reversed(acl_table()))
        self.assertEqual(env.run()["outcome"], "DONE")

    def test_powershell_51_wrapped_lists_are_read(self):
        env = self.env
        env.write_pack()
        vm = env.ps.state_doc()["vm"]
        env.ps.top_over = {"vm": {"value": vm, "Count": 1},
                           "nic": {"value": env.ps.state_doc()["nic"], "Count": 1}}
        env.ps.fw = [dict(fw_rule("gemini-room-block-tcp"), Alias={"value": ["vEthernet (Default Switch)"],
                                                                   "Count": 1}),
                     fw_rule("gemini-room-block-udp")]
        self.assertEqual(env.run()["outcome"], "DONE")

    def test_other_dict_shape_is_ps_output(self):
        env = self.env
        env.write_pack()
        env.ps.top_over = {"nic": {"Name": "x", "SwitchName": "Default Switch"}}
        self.assertCheckAbort("PS_OUTPUT")


# ---------------------------------------------------------------- check-step stops

class CheckStopTests(Base):
    def test_not_admin(self):
        self.env.write_pack()
        result = self.env.run(is_admin=lambda: False)
        self.assertEqual(result["outcome"], "ABORT:NOT_ADMIN")
        self.assertEqual(self.env.ps.calls, [])
        self.assertEqual(self.env.admin_job_files(), [])

    def test_not_packed_missing(self):
        result = self.assertCheckAbort("NOT_PACKED")
        self.assertEqual(self.env.abort_record()["detail"], "missing")
        self.assertEqual(self.env.ps.calls, [])
        self.assertEqual(result["job_id"], JOB)

    def test_not_packed_dry_run(self):
        self.env.write_pack(dry_run=True)
        self.assertCheckAbort("NOT_PACKED")
        self.assertEqual(self.env.abort_record()["detail"], "dry_run")

    def test_not_packed_too_big(self):
        self.env.write_pack(pad="x" * 70000)
        self.assertCheckAbort("NOT_PACKED")
        self.assertEqual(self.env.abort_record()["detail"], "size")

    def test_not_packed_bad_field_names_only_the_field(self):
        self.env.write_pack(in_payload_sha256="not-a-hash")
        self.assertCheckAbort("NOT_PACKED")
        self.assertEqual(self.env.abort_record()["detail"], "in_payload_sha256")

    def test_already_run(self):
        self.env.write_pack()
        folder = self.env.admin / "records" / JOB
        folder.mkdir(parents=True)
        (folder / "up.json").write_text(json.dumps({"outcome": "DONE", "ended_utc": "2026-12-15T00:00:00Z",
                                                    "started_utc": "2026-12-14T23:00:00Z"}), encoding="utf-8")
        result = self.env.run()
        self.assertEqual(result["outcome"], "ABORT:ALREADY_RUN")
        self.assertNoChange()

    def test_pack_stale_old(self):
        self.env.write_pack(created=T0 - timedelta(minutes=181))
        self.assertCheckAbort("PACK_STALE")

    def test_pack_stale_future(self):
        self.env.write_pack(created=T0 + timedelta(minutes=1))
        self.assertCheckAbort("PACK_STALE")

    def test_time_window_outside(self):
        self.env.clock.t = datetime(2026, 12, 15, 0, 0, 0, tzinfo=UTC)  # 09:00 KST
        self.env.write_pack()
        self.assertCheckAbort("TIME_WINDOW")
        self.assertEqual(self.env.ps.calls, [])

    def test_time_window_too_close_to_end(self):
        self.env.clock.t = datetime(2026, 12, 15, 2, 30, 0, tzinfo=UTC)  # 11:30 KST, 11:30 + 55 > 12:20
        self.env.write_pack()
        self.assertCheckAbort("TIME_WINDOW")

    def test_in_disk_changed_without_hash_text(self):
        env = self.env
        env.write_pack()
        common.write_payload(env.user_in, env.cfg["in_bytes"], b"other bytes")
        self.assertCheckAbort("IN_DISK_CHANGED")
        names = [n for n in env.admin_job_files() if n.startswith("up-abort-")]
        text = (env.admin / "records" / JOB / names[0]).read_text(encoding="utf-8")
        self.assertIsNone(HEX64.search(text))

    def test_admin_disk_broken(self):
        env = self.env
        env.write_pack()
        with open(env.admin_out, "r+b") as handle:
            handle.write(b"notavhdx")
        self.assertCheckAbort("DISK:BAD_SIGNATURE")

    def test_vm_not_off(self):
        self.env.write_pack()
        self.env.ps.running = True
        self.assertCheckAbort("VM_NOT_OFF")

    def test_vm_count(self):
        self.env.write_pack()
        self.env.ps.top_over = {"vm": []}
        self.assertCheckAbort("VM_COUNT")

    def test_vm_count_two(self):
        self.env.write_pack()
        doc = self.env.ps.state_doc()
        self.env.ps.top_over = {"vm": doc["vm"] * 2}
        self.assertCheckAbort("VM_COUNT")

    def test_enhanced_session_on(self):
        self.env.write_pack()
        self.env.ps.top_over = {"vmhost": [{"EnableEnhancedSessionMode": True}]}
        self.assertCheckAbort("ENHANCED_SESSION_ON")

    def test_no_checkpoint(self):
        self.env.write_pack()
        self.env.ps.top_over = {"snap": [{"Name": "clean-login", "SnapshotType": "Standard"}]}
        self.assertCheckAbort("NO_CHECKPOINT")

    def test_disk_attached_other_disk(self):
        self.env.write_pack()
        hdd = self.env.ps.hdd() + [{"Path": "C:\\gemini-room\\disks\\in.vhdx", "ControllerType": "SCSI",
                                    "ControllerNumber": 0, "ControllerLocation": 1}]
        self.env.ps.top_over = {"hdd": hdd}
        self.assertCheckAbort("DISK_ATTACHED")

    def test_disk_attached_admin_disk_only(self):
        self.env.write_pack()
        self.env.ps.top_over = {"hdd": [{"Path": self.env.admin_paths()[0], "ControllerType": "SCSI",
                                         "ControllerNumber": 0, "ControllerLocation": 0}]}
        self.assertCheckAbort("DISK_ATTACHED")

    def test_low_memory(self):
        self.env.write_pack()
        self.env.ps.top_over = {"mem": [{"FreePhysicalMemory": 1000000}]}
        self.assertCheckAbort("LOW_MEMORY")

    def test_net_adapter_two(self):
        self.env.write_pack()
        nic = self.env.ps.state_doc()["nic"]
        self.env.ps.top_over = {"nic": nic * 2}
        self.assertCheckAbort("NET_ADAPTER")

    def test_net_adapter_other_switch(self):
        self.env.write_pack()
        self.env.ps.top_over = {"nic": [{"Name": "x", "SwitchName": "External"}]}
        self.assertCheckAbort("NET_ADAPTER")

    def test_vm_memory(self):
        self.env.write_pack()
        self.env.ps.vm_over = {"MemoryMaximum": 4 * 1024 * MIB}
        self.assertCheckAbort("VM_MEMORY")

    def test_auto_checkpoint(self):
        self.env.write_pack()
        self.env.ps.vm_over = {"AutomaticCheckpointsEnabled": True}
        self.assertCheckAbort("AUTO_CHECKPOINT")

    def test_auto_start(self):
        self.env.write_pack()
        self.env.ps.vm_over = {"AutomaticStartAction": "StartIfRunning"}
        self.assertCheckAbort("AUTO_START")

    def test_gateway_two(self):
        self.env.write_pack()
        self.env.ps.gw = [{"IPAddress": "192.168.160.1", "PrefixLength": 20},
                          {"IPAddress": "192.168.161.1", "PrefixLength": 20}]
        self.assertCheckAbort("GATEWAY")

    def test_gateway_public(self):
        self.env.write_pack()
        self.env.ps.gw = [{"IPAddress": "8.8.8.8", "PrefixLength": 20}]
        self.assertCheckAbort("GATEWAY")

    def test_gateway_none(self):
        self.env.write_pack()
        self.env.ps.gw = []
        self.assertCheckAbort("GATEWAY")

    def test_gateway_with_extra_text(self):
        self.env.write_pack()
        self.env.ps.gw = [{"IPAddress": "192.168.160.1;x", "PrefixLength": 20}]
        self.assertCheckAbort("GATEWAY")

    def test_firewall_disabled(self):
        self.env.write_pack()
        self.env.ps.fw = [fw_rule("gemini-room-block-tcp", enabled="False"), fw_rule("gemini-room-block-udp")]
        self.assertCheckAbort("FIREWALL")

    def test_firewall_missing(self):
        self.env.write_pack()
        self.env.ps.fw = [fw_rule("gemini-room-block-tcp")]
        self.assertCheckAbort("FIREWALL")

    def test_firewall_other_interface(self):
        self.env.write_pack()
        self.env.ps.fw = [fw_rule("gemini-room-block-tcp", alias=("Ethernet",)), fw_rule("gemini-room-block-udp")]
        self.assertCheckAbort("FIREWALL")

    def test_ps_output_cp949_bytes(self):
        env = self.env
        env.write_pack()
        cp949 = json.dumps({"vm": [{"Name": "\ub124\ud2b8\uc6cc\ud06c"}]}, ensure_ascii=False).encode("cp949")
        names = []

        def fake_run(args, **kwargs):
            return subprocess.CompletedProcess(args, 0, stdout=cp949, stderr=b"")

        def wrapped(name, script):
            names.append(name)
            return upmod.run_ps(name, script, {})

        with mock.patch.object(upmod.subprocess, "run", side_effect=fake_run):
            result = env.run(ps=wrapped)
        self.assertEqual(result["outcome"], "ABORT:PS_OUTPUT")
        self.assertEqual(names, ["state"])
        self.assertNotIn("up.json", env.admin_job_files())


# ---------------------------------------------------------------- change-step stops

class ChangeStopTests(Base):
    def test_after_restore_two_adapters(self):
        env = self.env
        env.write_pack()
        nic = env.ps.state_doc()["nic"]
        env.ps.after_restore_over = {"nic": nic * 2}
        result = env.run()
        self.assertEqual(result["outcome"], "ABORT:AFTER_RESTORE")
        self.assertNotIn("attach", env.ps.names())
        self.assertNotIn("start", env.ps.names())
        self.assertEqual(env.up_record()["outcome"], "ABORT:AFTER_RESTORE")

    def net_case(self, table):
        env = self.env
        env.write_pack()
        env.ps.acl = table
        result = env.run()
        self.assertEqual(result["outcome"], "ABORT:NET_MISMATCH")
        self.assertNotIn("start", env.ps.names())
        self.assertNotIn("attach", env.ps.names())
        self.assertEqual(len(env.up_record()["acl_after"]), len(table))

    def test_net_seven_rows(self):
        self.net_case(acl_table()[:7])

    def test_net_nine_rows(self):
        table = acl_table()
        extra = dict(table[0], RemoteIPAddress="100.64.0.0/10", Weight=104)
        self.net_case(table + [extra])

    def test_net_deny_weight(self):
        table = acl_table()
        table[0] = dict(table[0], Weight=150)
        self.net_case(table)

    def test_net_allow_address(self):
        table = acl_table()
        table[1] = dict(table[1], RemoteIPAddress="192.168.160.2")
        self.net_case(table)

    def test_net_protocol(self):
        table = acl_table()
        table[1] = dict(table[1], Protocol="TCP")
        self.net_case(table)

    def test_restore_failed(self):
        self.env.write_pack()
        self.env.ps.rc["restore"] = 1
        self.assertEqual(self.env.run()["outcome"], "ABORT:RESTORE")
        self.assertNotIn("attach", self.env.ps.names())

    def test_acl_set_failed(self):
        self.env.write_pack()
        self.env.ps.rc["acl_reset"] = 1
        self.assertEqual(self.env.run()["outcome"], "ABORT:ACL_SET")
        self.assertNotIn("start", self.env.ps.names())

    def test_stage_admin_in_broken(self):
        env = self.env
        env.write_pack()

        def corrupt(fake):
            with open(env.admin_in, "r+b") as handle:
                handle.write(b"notavhdx")

        env.ps.hooks["acl_read"] = corrupt
        self.assertEqual(env.run()["outcome"], "ABORT:STAGE")
        self.assertNotIn("attach", env.ps.names())

    def test_stage_reread_hash_differs(self):
        env = self.env
        env.write_pack()
        real = common.write_payload

        def bad_write(path, size, data):
            real(path, size, b"X" + bytes(data[1:]))

        with mock.patch.object(common, "write_payload", side_effect=bad_write):
            self.assertEqual(env.run()["outcome"], "ABORT:STAGE")
        self.assertNotIn("attach", env.ps.names())

    def test_stage_out_not_zero(self):
        env = self.env
        env.write_pack()
        common.write_payload(env.admin_out, env.cfg["out_bytes"], b"old output")
        with mock.patch.object(common, "zero_payload", side_effect=lambda path, size: None):
            self.assertEqual(env.run()["outcome"], "ABORT:STAGE")
        self.assertNotIn("attach", env.ps.names())

    def test_stage_uses_step4_bytes_and_reads_user_disk_once(self):
        env = self.env
        env.write_pack()
        env.ps.hooks["firewall"] = lambda fake: common.write_payload(env.user_in, env.cfg["in_bytes"], b"swapped")
        real = common.read_payload
        user_reads = []

        def counting(path, size):
            if os.path.normcase(str(path)) == os.path.normcase(str(env.user_in)):
                user_reads.append(path)
            return real(path, size)

        with mock.patch.object(common, "read_payload", side_effect=counting):
            self.assertEqual(env.run()["outcome"], "DONE")
        self.assertEqual(len(user_reads), 1)
        self.assertEqual(sha(real(env.admin_in, env.cfg["in_bytes"])), sha(env.full_payload))

    def test_attach_failed_detaches_without_start(self):
        env = self.env
        env.write_pack()
        env.ps.rc["attach"] = 1
        self.assertEqual(env.run()["outcome"], "ABORT:ATTACH")
        names = env.ps.names()
        self.assertNotIn("start", names)
        self.assertEqual(names[-2:], ["detach", "disks"])

    def test_start_failed_but_running_is_stopped_then_detached(self):
        env = self.env
        env.write_pack()
        env.ps.start_rc = 1
        env.ps.polls_to_off = None
        self.assertEqual(env.run()["outcome"], "ABORT:START")
        names = env.ps.names()
        self.assertEqual(names[names.index("start"):], ["start", "state", "stop", "state", "detach", "disks"])
        self.assertEqual(names.count("stop"), 1)

    def test_start_failed_and_stop_fails_never_detaches(self):
        env = self.env
        env.write_pack()
        env.ps.start_rc = 1
        env.ps.polls_to_off = None
        env.ps.stop_works = False
        self.assertEqual(env.run()["outcome"], "ABORT:STOP_FAILED")
        self.assertNotIn("detach", env.ps.names())
        self.assertEqual(env.up_record()["outcome"], "ABORT:STOP_FAILED")

    def test_timeout_stops_once_then_detaches(self):
        env = self.env
        env.write_pack()
        env.ps.polls_to_off = None
        self.assertEqual(env.run()["outcome"], "TIMEOUT")
        names = env.ps.names()
        self.assertEqual(names.count("stop"), 1)
        self.assertEqual(names[-2:], ["detach", "disks"])
        self.assertGreaterEqual(env.clock.t - T0, timedelta(minutes=45))

    def test_wait_keeps_going_through_failed_state_reads(self):
        env = self.env
        env.write_pack()
        env.ps.polls_to_off = 6
        env.ps.state_fail = {1, 3, 4}
        self.assertEqual(env.run()["outcome"], "DONE")
        self.assertNotIn("stop", env.ps.names())

    def test_wait_through_raising_state_reads(self):
        env = self.env
        env.write_pack()
        env.ps.polls_to_off = 3
        count = {"n": 0}

        def flaky(fake):
            if fake._polls_active:
                count["n"] += 1
                if count["n"] == 1:
                    raise RuntimeError("read failed")

        env.ps.hooks["state"] = flaky
        self.assertEqual(env.run()["outcome"], "DONE")
        self.assertNotIn("stop", env.ps.names())

    def test_detach_failed(self):
        env = self.env
        env.write_pack()
        env.ps.detach_works = False
        self.assertEqual(env.run()["outcome"], "DETACH_FAILED")
        self.assertEqual(env.up_record()["outcome"], "DETACH_FAILED")


# ---------------------------------------------------------------- unexpected errors (first Judge, item 1)

class InternalErrorTests(Base):
    def test_check_step_exception(self):
        env = self.env
        env.write_pack()
        with mock.patch.object(common, "read_payload", side_effect=RuntimeError("boom")):
            result = env.run()
        self.assertEqual(result["outcome"], "ABORT:INTERNAL")
        self.assertNoChange()
        files = env.admin_job_files()
        self.assertNotIn("up.json", files)
        self.assertEqual(env.abort_record()["outcome"], "ABORT:INTERNAL")

    def test_start_exception_running_then_off(self):
        env = self.env
        env.write_pack()

        def started(fake):
            fake.running = True

        env.ps.raise_on["start"] = started
        env.ps.polls_to_off = None
        self.assertEqual(env.run()["outcome"], "ABORT:INTERNAL")
        names = env.ps.names()
        self.assertEqual(names[names.index("start"):], ["start", "state", "stop", "state", "detach", "disks"])
        self.assertEqual(env.up_record()["outcome"], "ABORT:INTERNAL")

    def test_start_exception_still_running_never_detaches(self):
        env = self.env
        env.write_pack()

        def started(fake):
            fake.running = True

        env.ps.raise_on["start"] = started
        env.ps.polls_to_off = None
        env.ps.stop_works = False
        self.assertEqual(env.run()["outcome"], "ABORT:STOP_FAILED")
        self.assertNotIn("detach", env.ps.names())

    def test_attach_exception_detaches_without_start(self):
        env = self.env
        env.write_pack()
        env.ps.raise_on["attach"] = RuntimeError
        self.assertEqual(env.run()["outcome"], "ABORT:INTERNAL")
        names = env.ps.names()
        self.assertNotIn("start", names)
        self.assertEqual(names[-2:], ["detach", "disks"])


# ---------------------------------------------------------------- dead runs, auto job

class StaleAndAutoTests(Base):
    def stale(self, job="old-job", minutes=200):
        folder = self.env.admin / "records" / job
        folder.mkdir(parents=True)
        record = {"schema": "gemini-room-up-1", "job_id": job, "run_id": RUN_ID, "outcome": "RUNNING",
                  "started_utc": upmod._stamp(T0 - timedelta(minutes=minutes)), "steps": []}
        (folder / "up.json").write_text(json.dumps(record), encoding="utf-8")
        return folder / "up.json"

    def test_stale_running_room_is_stopped_and_detached(self):
        env = self.env
        path = self.stale()
        env.write_pack()
        env.ps.running = True
        env.ps.polls_to_off = None
        env.ps.attached = list(env.admin_paths())
        result = env.run()
        self.assertEqual(result, {"job_id": "old-job", "outcome": "STALE_STOPPED"})
        self.assertEqual(env.ps.names(), ["state", "stop", "state", "detach", "disks"])
        closed = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(closed["outcome"], "STALE_STOPPED")
        self.assertIn("ended_utc", closed)
        self.assertEqual(env.admin_job_files(), [])

    def test_stale_off_room_with_disks_only_detaches(self):
        env = self.env
        self.stale()
        env.ps.attached = list(env.admin_paths())
        result = env.run("auto")
        self.assertEqual(result["outcome"], "STALE_STOPPED")
        self.assertNotIn("stop", env.ps.names())
        self.assertEqual(env.ps.names(), ["state", "detach", "disks"])

    def test_stale_stop_fails(self):
        env = self.env
        path = self.stale()
        env.ps.running = True
        env.ps.polls_to_off = None
        env.ps.stop_works = False
        self.assertEqual(env.run("auto")["outcome"], "ABORT:STOP_FAILED")
        self.assertNotIn("detach", env.ps.names())
        self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["outcome"], "ABORT:STOP_FAILED")

    def test_recent_running_record_is_not_stale(self):
        env = self.env
        self.stale(minutes=30)
        env.write_pack()
        env.ps.running = True
        self.assertCheckAbort("VM_NOT_OFF")

    def test_running_room_without_dead_record(self):
        env = self.env
        env.write_pack()
        env.ps.running = True
        self.assertCheckAbort("VM_NOT_OFF")
        self.assertNotIn("stop", env.ps.names())

    def test_auto_no_job(self):
        env = self.env
        result = env.run("auto")
        self.assertEqual(result["outcome"], "NO_JOB")
        self.assertEqual(env.ps.calls, [])
        self.assertFalse((env.admin / "records").exists() and any((env.admin / "records").iterdir()))

    def test_auto_only_old_pack(self):
        env = self.env
        env.write_pack(created=T0 - timedelta(minutes=300))
        self.assertEqual(env.run("auto")["outcome"], "NO_JOB")
        self.assertEqual(env.ps.calls, [])

    def test_auto_skips_dry_run_and_already_run(self):
        env = self.env
        env.write_pack("dry-job", dry_run=True)
        env.write_pack("done-job")
        (env.admin / "records" / "done-job").mkdir(parents=True)
        (env.admin / "records" / "done-job" / "up-abort-20261215T010000Z.json").write_text("{}", encoding="utf-8")
        self.assertEqual(env.run("auto")["outcome"], "NO_JOB")

    def test_auto_picks_newest(self):
        env = self.env
        env.write_pack("a-old", created=T0 - timedelta(minutes=60))
        env.write_pack("b-new", created=T0 - timedelta(minutes=5))
        result = env.run("auto")
        self.assertEqual(result, {"job_id": "b-new", "outcome": "DONE"})
        self.assertEqual(env.admin_job_files("b-new"), ["up.json"])
        self.assertEqual(env.admin_job_files("a-old"), [])


# ---------------------------------------------------------------- start checks, runner, environment

class StartCheckTests(Base):
    def setUp(self):
        super().setUp()
        env = self.env
        self.assets = env.admin / "manage-us-stock-strategy" / "assets"
        self.assets.mkdir(parents=True)
        self.cfg_path = self.assets / "gemini-room-config.json"
        self.up_path = self.assets / "gemini-room-up-config.json"
        self.cfg_path.write_text(json.dumps(env.cfg), encoding="utf-8")
        self.up_path.write_bytes(UP_CONFIG.read_bytes())
        self.exe = str(env.base / "py" / "pythonw.exe")
        self.files = {
            "gemini_room_up.py": sha(UP_SOURCE.read_bytes()),
            "gemini_room_common.py": sha((SCRIPTS / "gemini_room_common.py").read_bytes()),
            "gemini-room-config.json": sha(self.cfg_path.read_bytes()),
            "gemini-room-up-config.json": sha(self.up_path.read_bytes()),
        }
        self.hashes = env.admin / "hashes.json"
        self.write_hashes()

    def write_hashes(self, files=None, python_dir=None):
        data = {"schema": "gemini-room-hashes-1", "python_dir": python_dir or str(self.env.base / "py").lower(),
                "files": self.files if files is None else files}
        self.hashes.write_text(json.dumps(data), encoding="utf-8")

    def argv(self, *extra, drop=()):
        pairs = [("--repo", str(self.env.repo)), ("--admin-dir", str(self.env.admin)),
                 ("--hashes", str(self.hashes)), ("--config", str(self.cfg_path)), ("--up-config", str(self.up_path))]
        out = list(extra)
        for key, value in pairs:
            if key not in drop:
                out += [key, value]
        return out

    def main(self, argv, exe=None):
        env = self.env
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = upmod.main(argv, ps=env.ps, now=env.clock.now, sleep=env.clock.sleep, is_admin=lambda: True,
                              roots=env.roots, executable=exe or self.exe)
        return code, buffer.getvalue()

    def test_main_runs_with_pinned_copies(self):
        self.env.write_pack()
        code, out = self.main(self.argv("--job", JOB))
        self.assertEqual(code, 0)
        self.assertIn("gemini-room-up job=t-job outcome=DONE", out)

    def test_hash_differs(self):
        self.files["gemini_room_common.py"] = "0" * 64
        self.write_hashes()
        self.env.write_pack()
        code, out = self.main(self.argv("--job", JOB))
        self.assertEqual(code, 2)
        self.assertIn("outcome=ABORT:HASH", out)
        self.assertEqual(self.env.ps.calls, [])

    def test_config_changed_after_hash(self):
        self.up_path.write_bytes(UP_CONFIG.read_bytes() + b" ")
        code, out = self.main(self.argv("--job", JOB))
        self.assertIn("outcome=ABORT:HASH", out)
        self.assertEqual(self.env.ps.calls, [])

    def test_file_missing_from_table(self):
        del self.files["gemini_room_up.py"]
        self.write_hashes()
        code, out = self.main(self.argv("--job", JOB))
        self.assertIn("outcome=ABORT:HASH", out)
        self.assertEqual(self.env.ps.calls, [])

    def test_python_folder_differs(self):
        self.write_hashes(python_dir="c:\\python315")
        code, out = self.main(self.argv("--job", JOB))
        self.assertIn("outcome=ABORT:HASH", out)
        self.assertEqual(self.env.ps.calls, [])

    def test_python_name_differs(self):
        code, out = self.main(self.argv("--job", JOB), exe=str(self.env.base / "py" / "py.exe"))
        self.assertIn("outcome=ABORT:HASH", out)

    def test_admin_dir_outside_roots(self):
        argv = self.argv("--job", JOB, drop=("--admin-dir",)) + ["--admin-dir", str(self.env.base / "elsewhere")]
        code, out = self.main(argv)
        self.assertIn("outcome=ABORT:HASH", out)

    def test_required_arguments(self):
        for missing in ("--config", "--up-config", "--hashes"):
            with contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as caught:
                    self.main(self.argv("--job", JOB, drop=(missing,)))
            self.assertEqual(caught.exception.code, 2)
        self.assertEqual(self.env.ps.calls, [])

    def test_admin_disk_path_check(self):
        bad = Env(admin_name="Gemini#Room")
        self.addCleanup(bad.cleanup)
        bad.write_pack()
        result = bad.run()
        self.assertEqual(result["outcome"], "ABORT:DISK:PATH")
        self.assertEqual(bad.ps.calls, [])

    def test_check_admin_root(self):
        roots = upmod.ADMIN_ROOTS
        self.assertTrue(upmod.check_admin_root("C:\\Program Files\\InvestmentV2-GeminiRoom", roots))
        self.assertTrue(upmod.check_admin_root("C:\\ProgramData\\InvestmentV2-GeminiRoom", roots))
        self.assertFalse(upmod.check_admin_root("C:\\Program Files", roots))
        self.assertFalse(upmod.check_admin_root("C:\\Program Files\\", roots))
        self.assertFalse(upmod.check_admin_root("C:\\Program Files (x86)\\X", roots))
        self.assertFalse(upmod.check_admin_root("C:\\gemini-room\\admin", roots))
        self.assertFalse(upmod.check_admin_root("C:\\Program Files\\..\\gemini-room", roots))
        self.assertFalse(upmod.check_admin_root("Program Files\\X", roots))
        self.assertFalse(upmod.check_admin_root("\\\\server\\share\\X", roots))


class RunnerTests(Base):
    def test_child_env_is_a_fixed_table(self):
        admin = str(self.env.admin)
        hostile = {"COR_ENABLE_PROFILING": "1", "COR_PROFILER_PATH": "C:\\x\\p.dll",
                   "PSModulePath": "C:\\Users\\someone\\Documents\\WindowsPowerShell\\Modules",
                   "COMPUTERNAME": "ATTACKER"}
        seen = []

        def fake_run(args, **kwargs):
            seen.append((args, kwargs))
            return subprocess.CompletedProcess(args, 0, stdout=b"\xef\xbb\xbf{\"a\": 1}", stderr=b"")

        with mock.patch.dict(os.environ, hostile), mock.patch.object(upmod.subprocess, "run", side_effect=fake_run), \
                mock.patch.object(upmod, "computer_name", return_value="TESTPC"):
            rc, text = upmod.run_ps("state", "x", upmod.child_env(admin))
        self.assertEqual((rc, text), (0, "{\"a\": 1}"))
        args, kwargs = seen[0]
        self.assertEqual(args, [upmod.POWERSHELL_EXE, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
                                "-Command", "x"])
        env = kwargs["env"]
        self.assertEqual(set(env), CHILD_ENV_KEYS)
        self.assertNotIn("COR_ENABLE_PROFILING", env)
        self.assertNotIn("COR_PROFILER_PATH", env)
        self.assertEqual(env["PSModulePath"], "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\Modules")
        self.assertEqual(env["TEMP"], os.path.join(admin, "tmp"))
        self.assertEqual(env["COMPUTERNAME"], "TESTPC")
        self.assertEqual(kwargs["cwd"], "C:\\Windows\\System32")
        self.assertEqual(kwargs["creationflags"], 0x08000000)
        self.assertEqual(kwargs["timeout"], 120)
        self.assertTrue(kwargs["capture_output"])

    def test_up_default_runner_uses_child_env(self):
        env = self.env
        env.write_pack()
        hostile = {"COR_ENABLE_PROFILING": "1", "COR_PROFILER_PATH": "C:\\x\\p.dll"}
        seen = []

        def fake_run(args, **kwargs):
            seen.append(kwargs["env"])
            return subprocess.CompletedProcess(args, 0, stdout="\ub124".encode("cp949"), stderr=b"")

        with mock.patch.dict(os.environ, hostile), mock.patch.object(upmod.subprocess, "run", side_effect=fake_run), \
                mock.patch.object(upmod, "computer_name", return_value="TESTPC"):
            result = upmod.up(env.repo, env.admin, env.cfg, env.ucfg, JOB, ps=None, now=env.clock.now,
                              sleep=env.clock.sleep, is_admin=lambda: True, roots=env.roots)
        self.assertEqual(result["outcome"], "ABORT:PS_OUTPUT")
        self.assertEqual(len(seen), 1)
        self.assertEqual(set(seen[0]), CHILD_ENV_KEYS)
        self.assertEqual(seen[0]["COMPUTERNAME"], "TESTPC")

    def test_child_env_without_computer_name(self):
        with mock.patch.dict(os.environ, {"COMPUTERNAME": "ATTACKER"}), \
                mock.patch.object(upmod, "computer_name", return_value=None):
            env = upmod.child_env(str(self.env.admin))
        self.assertEqual(set(env), CHILD_ENV_KEYS - {"COMPUTERNAME"})

    def test_computer_name_shape(self):
        self.assertEqual(upmod.computer_name(api=lambda: "DONGHAN"), "DONGHAN")
        self.assertEqual(upmod.computer_name(api=lambda: "PC_01-a"), "PC_01-a")
        for bad in ("", "A" * 16, "a b", "a\nb", "A\n", "a.b", "a'b", None, 1):
            self.assertIsNone(upmod.computer_name(api=lambda bad=bad: bad), repr(bad))

        def broken():
            raise OSError("no api")
        self.assertIsNone(upmod.computer_name(api=broken))

    @unittest.skipUnless(sys.platform == "win32", "Windows API")
    def test_computer_name_from_windows_api(self):
        with mock.patch.dict(os.environ, {"COMPUTERNAME": "ATTACKER", "_CLUSTER_NETWORK_NAME_": "ATTACKER"}):
            name = upmod.computer_name()
        self.assertIsNotNone(name)
        self.assertNotEqual(name, "ATTACKER")

    def test_runner_failure_and_decode(self):
        with mock.patch.object(upmod.subprocess, "run", side_effect=subprocess.TimeoutExpired("x", 1)):
            self.assertEqual(upmod.run_ps("state", "x", {}), (-1, None))
        self.assertIsNone(upmod.decode_output("\ub124\ud2b8".encode("cp949")))
        self.assertEqual(upmod.decode_output(b"\xef\xbb\xbf[]"), "[]")

    def test_template_values_are_checked(self):
        for bad in ("a'b", "a;b", "a$b"):
            with self.assertRaises(ValueError):
                upmod.build("state", vm=bad)
        with self.assertRaises(ValueError):
            upmod.build("acl_reset", vm="Ubuntu 22.04 LTS", gw="192.168.160.1;x", p_dns=53, w_dns=200, p_dhcp=67,
                        w_dhcp=199)
        with self.assertRaises(ValueError):
            upmod.build("acl_reset", vm="Ubuntu 22.04 LTS", gw="8.8.8.8", p_dns=53, w_dns=200, p_dhcp=67,
                        w_dhcp=199)
        with self.assertRaises(ValueError):
            upmod.build("attach", vm="Ubuntu 22.04 LTS", in_path="C:\\x'y\\in.vhdx", out_path="C:\\x\\out.vhdx")
        with self.assertRaises(ValueError):
            upmod.build("firewall", names=["a'b"])
        text = upmod.build("acl_reset", vm="Ubuntu 22.04 LTS", gw="192.168.160.1", p_dns=53, w_dns=200, p_dhcp=67,
                           w_dhcp=199)
        self.assertIn("-RemoteIPAddress '192.168.160.1' -RemotePort 53 -Protocol UDP -Weight 200", text)

    def test_config_checks(self):
        for bad in ("Ubuntu'x", "Ubuntu;x", "Ubuntu$x"):
            cfg = dict(self.env.cfg, vm_name=bad)
            with self.assertRaises(ValueError):
                common.validate_config(cfg)
        good = json.loads(UP_CONFIG.read_text(encoding="utf-8"))
        upmod.validate_up_config(good)
        for key, value in (("switch_alias", "vEthernet 'x'"), ("windows_kst", [["12:20", "10:30"]]),
                           ("windows_kst", [["24:00", "24:30"]]), ("min_free_mb", 0), ("poll_seconds", True),
                           ("firewall_rules", ["a;b"]), ("acl_allow", {"dns": [53, 200]}),
                           ("acl_deny", [["10.0.0.1/8", 100]])):
            with self.assertRaises(ValueError, msg=key):
                upmod.validate_up_config(dict(good, **{key: value}))
        with self.assertRaises(ValueError):
            upmod.validate_up_config(dict(good, extra=1))

    def test_real_up_config_values(self):
        self.assertEqual(json.loads(UP_CONFIG.read_text(encoding="utf-8")), EXPECTED_UP_CONFIG)

    def test_kst_is_fixed_utc_plus_nine(self):
        ucfg = EXPECTED_UP_CONFIG
        at = lambda h, m, s=0: datetime(2026, 12, 15, h, m, s, tzinfo=UTC)  # noqa: E731
        self.assertTrue(upmod.in_time_window(at(1, 30), ucfg, 40))
        self.assertFalse(upmod.in_time_window(at(1, 29, 59), ucfg, 40))
        self.assertTrue(upmod.in_time_window(at(2, 25), ucfg, 40))     # 11:25 KST + 55 = 12:20
        self.assertFalse(upmod.in_time_window(at(2, 25, 1), ucfg, 40))
        self.assertTrue(upmod.in_time_window(at(11, 0), ucfg, 40))     # 20:00 KST
        self.assertFalse(upmod.in_time_window(at(12, 0), ucfg, 40))    # 21:00 KST + 55 > 21:30


# ---------------------------------------------------------------- preflight

class PreflightTests(Base):
    def preflight(self, job=None):
        env = self.env
        return upmod.preflight(env.repo, env.admin, env.cfg, env.ucfg, job, ps=env.ps, now=env.clock.now,
                               is_admin=lambda: True, roots=env.roots)

    def test_reads_only_and_shows_stale_gateway(self):
        env = self.env
        env.write_pack()
        env.ps.acl = acl_table(gw="192.168.100.1")
        ok, lines = self.preflight(JOB)
        self.assertTrue(set(env.ps.names()) <= {"state", "gateway", "firewall", "acl_read"})
        self.assertNoChange()
        self.assertFalse((env.admin / "records").exists())
        self.assertIn("GATEWAY_STALE yes", lines)
        self.assertIn("IN_DISK_CHANGED ok", lines)
        self.assertIn("free_mb=%d" % (3986452 // 1024), lines)
        self.assertTrue(ok)

    def test_outside_window_still_lists_everything(self):
        env = self.env
        env.clock.t = datetime(2026, 12, 15, 0, 0, 0, tzinfo=UTC)
        ok, lines = self.preflight()
        self.assertFalse(ok)
        self.assertIn("TIME_WINDOW fail", lines)
        self.assertTrue(any(line.startswith("free_mb=") for line in lines))
        self.assertIn("GATEWAY_STALE no", lines)
        self.assertIn("FIREWALL ok", lines)
        self.assertNoChange()

    def test_main_preflight(self):
        env = self.env
        assets = env.admin / "manage-us-stock-strategy" / "assets"
        assets.mkdir(parents=True)
        (assets / "gemini-room-config.json").write_text(json.dumps(env.cfg), encoding="utf-8")
        (assets / "gemini-room-up-config.json").write_bytes(UP_CONFIG.read_bytes())
        files = {"gemini_room_up.py": sha(UP_SOURCE.read_bytes()),
                 "gemini_room_common.py": sha((SCRIPTS / "gemini_room_common.py").read_bytes()),
                 "gemini-room-config.json": sha((assets / "gemini-room-config.json").read_bytes()),
                 "gemini-room-up-config.json": sha(UP_CONFIG.read_bytes())}
        hashes = env.admin / "hashes.json"
        hashes.write_text(json.dumps({"schema": "gemini-room-hashes-1", "python_dir": str(env.base / "py"),
                                      "files": files}), encoding="utf-8")
        argv = ["--preflight", "--repo", str(env.repo), "--admin-dir", str(env.admin), "--hashes", str(hashes),
                "--config", str(assets / "gemini-room-config.json"),
                "--up-config", str(assets / "gemini-room-up-config.json")]
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = upmod.main(argv, ps=env.ps, now=env.clock.now, is_admin=lambda: True, roots=env.roots,
                              executable=str(env.base / "py" / "python.exe"))
        self.assertEqual(code, 0)
        self.assertIn("gemini-room-up preflight job=- outcome=OK", buffer.getvalue())
        self.assertNoChange()


# ---------------------------------------------------------------- unpack --disk-dir

class UnpackDiskDirTests(unittest.TestCase):
    def test_disk_dir_is_passed(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, True)
        with mock.patch.object(unpackmod.common, "load_config", return_value={"x": 1}), \
                mock.patch.object(unpackmod, "unpack", return_value={"job_id": "j1", "status": "NO_OUTPUT"}) as fake, \
                contextlib.redirect_stdout(io.StringIO()):
            code = unpackmod.main(["--job", "j1", "--disk-dir", folder])
        self.assertEqual(code, 2)
        self.assertEqual(fake.call_args.kwargs["disk_dir"], folder)

    def test_relative_disk_dir_refused(self):
        with mock.patch.object(unpackmod, "unpack") as fake, contextlib.redirect_stdout(io.StringIO()):
            code = unpackmod.main(["--job", "j1", "--disk-dir", "relative\\disks"])
        self.assertEqual(code, 2)
        fake.assert_not_called()

    def test_without_disk_dir_passes_none(self):
        with mock.patch.object(unpackmod.common, "load_config", return_value={"x": 1}), \
                mock.patch.object(unpackmod, "unpack", return_value={"job_id": "j1", "status": "NO_OUTPUT"}) as fake, \
                contextlib.redirect_stdout(io.StringIO()):
            unpackmod.main(["--job", "j1"])
        self.assertIsNone(fake.call_args.kwargs["disk_dir"])


# ---------------------------------------------------------------- source contracts

class SourceContractTests(unittest.TestCase):
    def setUp(self):
        self.text = UP_SOURCE.read_text(encoding="utf-8")
        self.tree = ast.parse(self.text)

    def test_ascii_and_short_lines(self):
        self.assertTrue(self.text.isascii())
        for number, line in enumerate(self.text.replace("\r", "").split("\n"), start=1):
            self.assertLessEqual(len(line), 120, number)

    def test_one_subprocess_import_and_one_call_inside_run_ps(self):
        imports = [node for node in ast.walk(self.tree) if isinstance(node, (ast.Import, ast.ImportFrom))]
        names = [alias.name for node in imports for alias in node.names] + \
                [node.module for node in imports if isinstance(node, ast.ImportFrom)]
        self.assertEqual(sum(1 for line in self.text.splitlines() if line.strip() == "import subprocess"), 1)
        self.assertEqual(names.count("subprocess"), 1)
        for banned in ("tarfile", "gemini_room_unpack", "gemini_room_gate"):
            self.assertNotIn(banned, names)
        calls = []
        for func in ast.walk(self.tree):
            if isinstance(func, ast.FunctionDef):
                for node in ast.walk(func):
                    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                            and isinstance(node.func.value, ast.Name) and node.func.value.id == "subprocess"):
                        calls.append((func.name, node.func.attr))
        self.assertEqual(calls, [("run_ps", "run")])
        self.assertEqual(len(re.findall(r"subprocess\.run\(", self.text)), 1)

    def test_templates(self):
        self.assertEqual(sorted(upmod.PS), sorted(["state", "gateway", "firewall", "restore", "acl_reset",
                                                   "acl_read", "attach", "start", "stop", "detach", "disks"]))
        found = set()
        for name, template in upmod.PS.items():
            self.assertTrue(template.startswith("[Console]::OutputEncoding = [System.Text.Encoding]::UTF8;"), name)
            found |= set(re.findall(r"(?<![A-Za-z])[A-Z][A-Za-z]+-[A-Z][A-Za-z]+", template))
        self.assertTrue(found <= ALLOWED_CMDLETS, found - ALLOWED_CMDLETS)
        stops = [name for name, template in upmod.PS.items() if "Stop-VM" in template]
        self.assertEqual(stops, ["stop"])
        self.assertEqual(self.text.count("Stop-VM"), 1)
        self.assertIn("-TurnOff -Force", upmod.PS["stop"])
        for name in ("state", "gateway", "firewall", "acl_read", "disks"):
            self.assertTrue(upmod.PS[name].endswith("ConvertTo-Json -Compress -Depth 4"), name)

    def test_forbidden_words(self):
        for word in ("Set-VMHost", "Set-VM ", "Checkpoint-VM", "Remove-VM ", "Remove-VMSnapshot", "New-",
                     "Set-NetFirewall", "Remove-NetFirewall", "Disable-NetFirewall", "Mount-VHD", "Copy-VMFile",
                     "Enable-", "Invoke-Expression", "iex ", "gemini_worker"):
            self.assertNotIn(word, self.text, word)

    def test_stop_called_only_from_stop_and_confirm(self):
        callers = set()
        for func in ast.walk(self.tree):
            if isinstance(func, ast.FunctionDef):
                for node in ast.walk(func):
                    if (isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant)
                            and node.args[0].value == "stop"):
                        callers.add(func.name)
        self.assertEqual(callers, {"stop_and_confirm"})
        self.assertNotIn("sys.path.insert", self.text)
        self.assertIn("sys.path.append(", self.text)


class RegisterScriptTests(unittest.TestCase):
    def setUp(self):
        self.raw = REGISTER.read_bytes()
        self.text = self.raw.decode("ascii")

    def first(self, pattern):
        match = re.search(pattern, self.text)
        self.assertIsNotNone(match, pattern)
        return match.start()

    def test_principal_and_no_password(self):
        self.assertEqual(self.text.count("-RunLevel Highest"), 1)
        self.assertEqual(self.text.count("ServiceAccount"), 1)
        self.assertEqual(self.text.count("NT AUTHORITY\\SYSTEM"), 1)
        principal = [line for line in self.text.splitlines() if "New-ScheduledTaskPrincipal" in line]
        self.assertEqual(len(principal), 1)
        for word in ("-RunLevel Highest", "ServiceAccount", "NT AUTHORITY\\SYSTEM"):
            self.assertIn(word, principal[0])
        for word in ("-LogonType Interactive", "-Password", "S4U"):
            self.assertNotIn(word, self.text)
        for sid in ("S-1-5-32-544", "S-1-5-18", "S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464"):
            self.assertIn(sid, self.text)

    def test_no_self_location_and_nothing_dangerous(self):
        for word in ("$PSScriptRoot", "$PSCommandPath", "$MyInvocation", "Invoke-Expression", "iex ",
                     "DownloadString", "Start-Process", "Remove-Item"):
            self.assertNotIn(word, self.text, word)

    def test_checks_come_before_registering(self):
        register = self.first(r"(?<![A-Za-z])Register-ScheduledTask ")
        for pattern in (r"-Recurse", r"GetOwner\(", r"pyvenv\.cfg", r"\._pth", r"ADMIN_DIR_OWNER'",
                        r"COPY_HASH_EXPECTED", r"COPY_HASH_REPO", r"PYTHON_WRITABLE", r"PYTHON_PLACE"):
            self.assertLess(self.first(pattern), register, pattern)
        copy_at = self.first(r"WriteAllBytes\(\$target")
        compare = self.first(r"\$copyHash -ne \$expected\[\$name\]")
        self.assertLess(copy_at, compare)
        self.assertLess(compare, register)

    def test_action_and_limits(self):
        self.assertIn("--job auto", self.text)
        self.assertIn("-I -S", self.text)
        self.assertIn("-MultipleInstances IgnoreNew", self.text)
        self.assertIn("[int]$roomCfg.max_minutes + [int]$upCfg.stale_extra_minutes", self.text)
        self.assertIn("New-VHD -Path $diskPath -SizeBytes", self.text)
        self.assertIn("-Fixed", self.text)
        self.assertIn("'C:\\Program Files\\InvestmentV2-GeminiRoom'", self.text)
        self.assertNotIn("%", re.sub(r"'[^'\n]*'", "", self.text).replace("-f `", ""))

    def test_ascii(self):
        self.assertTrue(self.raw.isascii())


if __name__ == "__main__":
    unittest.main()
