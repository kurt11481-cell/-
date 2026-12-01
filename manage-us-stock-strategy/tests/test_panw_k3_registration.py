"""panw-k3: PANW added to the approved new-buy products; its canonical registry identity verified.

Reads the real registry, alert policy and auto_core_tickets constants. Nothing here writes a repository
file or calls a broker.
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = SKILL_ROOT.parent
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import auto_core_tickets as tickets  # noqa: E402
import portfolio_exposure as pe  # noqa: E402
import reconcile_broker_state as cli  # noqa: E402
from validate_registry_consistency import validate_registry_consistency  # noqa: E402
from validation_common import canonical_hash  # noqa: E402

REGISTRY = REPO_ROOT / "workspace/policies/instrument_registry.json"
POLICY = REPO_ROOT / "stock-strategy-system/alert_policy.json"
APPROVED_BEFORE = ("BE", "MU", "NBIS", "DELL", "AMD", "SOXL", "TQQQ", "DRAM", "PWR", "LITE", "PLTR", "CRWD")
CARD_STOCK_CORE_BEFORE = ["BE", "MU", "NBIS", "DELL", "AMD", "PWR", "LITE", "PLTR", "CRWD"]
IDENTITY_ERROR = "canonical instrument registry record is missing or unverified"


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


class RegistryRecordTests(unittest.TestCase):
    """(a) (b) the PANW registry record and the policy hash."""

    def test_a_panw_is_verified_and_no_record_is_buy_approved(self) -> None:
        registry = _load(REGISTRY)
        instruments = registry["instruments"]
        record = instruments["PANW"]
        self.assertTrue(record["identity_status"].startswith("verified"))
        self.assertEqual(record["identity_verification_status"], "VERIFIED")
        self.assertEqual(record["legal_issuer_name"], "Palo Alto Networks, Inc.")
        self.assertEqual(record["official_identity_source_type"], "SEC_10_K")
        self.assertTrue(record["official_identity_source_url"].startswith(
            "https://www.sec.gov/Archives/edgar/data/1327567/"))
        self.assertEqual((record["instrument_type"], record["leverage_factor"], record["leverage_factor_status"]),
                         ("stock", 1.0, "verified"))
        self.assertEqual(record["trading_currency"], "USD")
        self.assertIsNone(record["confirmation_proxy"])
        self.assertIs(record["watchlist_approved"], False)
        self.assertEqual(record["candidate_status"], "inactive")
        self.assertIs(record["short_sale_approved"], False)
        for symbol, entry in instruments.items():
            with self.subTest(symbol=symbol):
                self.assertIs(entry["new_buy_instrument_approved"], False)
        self.assertEqual(registry["registry_version"], "2026-09-02-lmt-instrument-registry-v1")
        self.assertIs(registry["authority"]["can_place_or_schedule_orders"], False)

    def test_b_registry_and_policy_hash_validate(self) -> None:
        registry, policy = _load(REGISTRY), _load(POLICY)
        result = validate_registry_consistency(registry, policy, REGISTRY)
        self.assertEqual(result["status"], "VALIDATED", result["errors"])
        self.assertEqual(result["errors"], [])
        self.assertEqual(policy["decision_harness"]["instrument_registry_authority"]["required_canonical_sha256"],
                         canonical_hash(registry))
        self.assertFalse(result["order_authority"])


class PolicyValueTests(unittest.TestCase):
    """(c) PANW enters the exposure policy; thresholds and the existing order stay."""

    def test_c_policy_adds_panw_only(self) -> None:
        section = _load(POLICY)["portfolio_exposure_policy"]
        self.assertEqual(section["nominal_multipliers"]["PANW"], 1)
        self.assertEqual(section["card_stock_core"], CARD_STOCK_CORE_BEFORE + ["PANW"])
        self.assertEqual(section["card_stock_core"][-1], "PANW")
        thresholds = section["thresholds"]
        self.assertEqual(thresholds["hard_ceiling_when_exposure_gte"], 1.9)
        self.assertEqual(thresholds["reduce_when_exposure_gte"], 1.85)
        self.assertEqual(section["target_exposure"], 1.55)
        self.assertEqual(section["single_stock_nominal_cap"], 0.4)
        self.assertEqual(section["allowed_index_etfs"], ["SOXL", "TQQQ", "DRAM", "QQQ"])
        self.assertEqual(section["add_default"], "card_add_stock_only")
        self.assertIs(section["order_authority"], False)
        self.assertEqual(section["quantity_authority"], "none")

    def test_c_missing_earnings_record_blocks_panw(self) -> None:
        config = pe.exposure_config(_load(POLICY))
        self.assertEqual(pe.increase_blockers("PANW", config=config, weights={}, peaks={}, earnings=None,
                                              calendar_sessions=[], buy_session=None),
                         ["EARNINGS_DATE_UNVERIFIED"])


class TicketConstantTests(unittest.TestCase):
    """(d) APPROVED_BUY gains PANW; the index and parking lists stay."""

    def test_d_approved_buy(self) -> None:
        self.assertEqual(tickets.APPROVED_BUY, APPROVED_BEFORE + ("PANW",))
        self.assertEqual(tickets.INDEX_ETFS, ("SOXL", "TQQQ", "DRAM", "QQQ"))
        self.assertEqual(tickets.PARKING_ETFS, ("QQQ",))
        self.assertEqual(tickets.AUTHORITY, {"order_authority": False, "quantity_authority": "ORDER_TICKET_HUMAN_ENTRY",
                                             "execution_quantity": None})


class ReconcileIdentityTests(unittest.TestCase):
    """(e) a held PANW is recognised by the canonical registry identity check."""

    def test_e_canonical_identity_panw(self) -> None:
        self.assertEqual(cli.canonical_identity_errors({"PANW"}, REGISTRY), [])


class ContrastTests(unittest.TestCase):
    """(f) symbols outside the change stay unapproved."""

    def test_f_unapproved_symbols_stay_out(self) -> None:
        for symbol in ("NOW", "NTSK"):
            with self.subTest(symbol=symbol):
                self.assertNotIn(symbol, tickets.APPROVED_BUY)
        self.assertEqual(cli.canonical_identity_errors({"RBRK"}, REGISTRY), [f"RBRK: {IDENTITY_ERROR}"])


if __name__ == "__main__":
    unittest.main()
