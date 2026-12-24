#!/usr/bin/env python3
"""Test regresi heuristic audit_quality.py (stdlib unittest saja).

Jalankan: python3 tools/test_audit_quality.py
Kasus REGRESSION menandai bug yang ditemukan pada review diff 2026-12-24:
apostrof melengkung, kontraksi perfect/future, negasi & adverb -ly,
irregular struck, participle berkait hubung, dan modal klausa bawahan
pada RoutePlannerButtonTip.
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from xml.sax.saxutils import escape

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "audit_quality", os.path.join(_HERE, "audit_quality.py"))
aq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(aq)


class TestHasPerf(unittest.TestCase):
    def test_irregular_participles(self) -> None:
        self.assertTrue(aq.has_perf("Has gone mad."))
        self.assertTrue(aq.has_perf("has become tame"))
        self.assertTrue(aq.has_perf("has been dismissed"))

    def test_adverb_between_aux_and_participle(self) -> None:
        self.assertTrue(aq.has_perf("has just arrived"))
        self.assertTrue(aq.has_perf("has only just arrived"))
        self.assertTrue(aq.has_perf("has successfully removed the implant"))

    def test_regression_contractions(self) -> None:
        # REGRESSION: dulu False, kini True.
        self.assertTrue(aq.has_perf("You've changed your settings"))
        self.assertTrue(aq.has_perf("She's gone mad"))
        self.assertTrue(aq.has_perf("She hasn't been seen"))
        self.assertTrue(aq.has_perf("We've reached the coordinates"))

    def test_regression_negation_and_ly_adverbs(self) -> None:
        self.assertTrue(aq.has_perf("have not selected a project"))
        self.assertTrue(aq.has_perf("has accidentally overdosed"))

    def test_regression_more_irregulars_and_hyphen(self) -> None:
        self.assertTrue(aq.has_perf("We have struck {0}!"))
        self.assertTrue(aq.has_perf("have cut the wire"))
        self.assertTrue(aq.has_perf("has short-circuited"))

    def test_negatives(self) -> None:
        self.assertFalse(aq.has_perf("have no healthy colonists"))
        self.assertFalse(aq.has_perf("has a long history"))
        # -en yang bukan participle tidak boleh lolos.
        self.assertFalse(aq.has_perf("They have ten children"))


class TestHasFut(unittest.TestCase):
    def test_plain_forms(self) -> None:
        self.assertTrue(aq.has_fut("will attack"))
        self.assertTrue(aq.has_fut("They won't be usable"))
        self.assertTrue(aq.has_fut("would block the spot"))

    def test_regression_curly_apostrophe(self) -> None:
        self.assertTrue(aq.has_fut("It won\u2019t work"))

    def test_regression_ll_contractions(self) -> None:
        self.assertTrue(aq.has_fut("You'll lose power every time"))
        self.assertTrue(aq.has_fut("she'll be here soon"))

    def test_negative(self) -> None:
        self.assertFalse(aq.has_fut("is approaching"))


class TestHasModal(unittest.TestCase):
    def test_forms(self) -> None:
        self.assertTrue(aq.has_modal("You can select"))
        self.assertTrue(aq.has_modal("not able to do any work"))
        self.assertTrue(aq.has_modal("allows you to rest"))
        self.assertTrue(aq.has_modal("cannot be used"))
        self.assertTrue(aq.has_modal("You can\u2019t do that"))


class TestImperativeCalque(unittest.TestCase):
    def test_modal_in_later_en_sentence_is_legit(self) -> None:
        pair = ("Core", "FactionSelectionDesc",
                "Select the factions in the world. "
                "You can select up to {0} factions total.",
                "Pilih faksi di dunia. "
                "Anda dapat memilih hingga {0} faksi.")
        self.assertFalse(aq.imperative_calque(pair))

    def test_regression_subordinate_modal_same_sentence(self) -> None:
        # RoutePlannerButtonTip: modal sah di klausa bawahan kalimat yang sama.
        pair = ("Core", "RoutePlannerButtonTip",
                "Click to enter the planning mode where you can plan "
                "your journey and calculate distance between waypoints.",
                "Klik untuk masuk mode perencanaan, di mana Anda bisa "
                "merencanakan perjalanan dan menghitung jarak antar titik.")
        self.assertFalse(aq.imperative_calque(pair))

    def test_genuine_calque_same_sentence(self) -> None:
        pair = ("Core", "Synthetic",
                "Select a target.",
                "Anda dapat memilih target.")
        self.assertTrue(aq.imperative_calque(pair))

    def test_no_aligned_id_sentence(self) -> None:
        pair = ("Core", "SyntheticNoAlign",
                "Wait here. Click the button.",
                "Tunggu di sini.")
        self.assertFalse(aq.imperative_calque(pair))

    def test_sentence_split_abbreviation(self) -> None:
        sents = aq.split_sentences("Click e.g. the button. Then wait.")
        self.assertEqual(len(sents), 2)


def _kind_of(categories, title_prefix: str) -> str:
    for title, _items, kind in categories:
        if title.startswith(title_prefix):
            return kind
    raise AssertionError(f"kategori tidak ditemukan: {title_prefix}")


def _count_of(categories, title_prefix: str) -> int:
    for title, items, _kind in categories:
        if title.startswith(title_prefix):
            return len(items)
    raise AssertionError(f"kategori tidak ditemukan: {title_prefix}")


class TestQualityGateClassification(unittest.TestCase):
    def test_identical_special_cases_are_warning_not_error(self) -> None:
        pairs = [
            ("Core", "ContentSource_SteamWorkshop",
             "Steam Workshop", "Steam Workshop"),
            ("Core", "ScenariosSteamWorkshop",
             "Steam Workshop", "Steam Workshop"),
            ("Core", "BabyTalk", "ba,bah,boo,buh,ga,gah", "ba,bah,boo,buh,ga,gah"),
            ("Ideology", "RoleApparelRequirementIncompatibleFaction_Disallowed_Tribal",
             "non-tribal", "non-tribal"),
        ]
        categories, inconsistent = aq.build_categories(pairs, show_all=False)
        self.assertEqual(_kind_of(categories, "IDENTIK"), "warning")
        self.assertEqual(_count_of(categories, "IDENTIK"), 4)
        totals = aq.summarize_totals(categories, inconsistent)
        self.assertEqual(totals["errors_total"], 0)
        self.assertEqual(aq.strict_exit_code(totals["errors_total"], True), 0)

    def test_inconsistent_groups_warn_not_error(self) -> None:
        pairs = [
            ("Core", "TileA", "This tile is very impassable indeed.",
             "Petak ini tidak dapat dilalui sama sekali."),
            ("Core", "TileB", "This tile is very impassable indeed.",
             "Petak ini tidak dapat dilewati sama sekali."),
        ]
        _categories, inconsistent = aq.build_categories(pairs, show_all=False)
        self.assertEqual(len(inconsistent), 1)
        totals = aq.summarize_totals([], inconsistent)
        self.assertEqual(totals["errors_total"], 0)
        self.assertEqual(totals["warnings_total"], 1)
        self.assertEqual(totals["inconsistency_group_count"], 1)
        self.assertEqual(totals["unique_warning_keys"], 2)
        self.assertEqual(aq.strict_exit_code(totals["errors_total"], True), 0)

    def test_genuine_errors_are_error_kind(self) -> None:
        pairs = [
            # Imperatif calque asli.
            ("Core", "SyntheticImp", "Select a target.",
             "Anda dapat memilih target."),
            # Sisa >=2 kata Inggris umum di ID.
            ("Core", "SyntheticEng", "You can do this well.",
             "You can do this dengan baik."),
            # Rasio panjang janggal (ID jauh lebih pendek dari EN).
            ("Core", "SyntheticRatio",
             "The caravan will arrive at the colony tomorrow morning.",
             "Karavan tiba."),
        ]
        categories, _inconsistent = aq.build_categories(pairs, show_all=False)
        self.assertEqual(
            _kind_of(categories, "Imperatif"), "error")
        self.assertEqual(_count_of(categories, "Imperatif"), 1)
        self.assertEqual(
            _kind_of(categories, "ID mengandung"), "error")
        self.assertEqual(_count_of(categories, "ID mengandung"), 1)
        self.assertEqual(
            _kind_of(categories, "Rasio panjang"), "error")
        self.assertEqual(_count_of(categories, "Rasio panjang"), 1)

    def test_real_error_fails_strict(self) -> None:
        totals = aq.summarize_totals(
            [("ID mengandung >=2 kata Inggris umum",
              [("Core", "K", "You can do this well.",
                "You can do this dengan baik.")], "error")],
            [])
        self.assertEqual(totals["errors_total"], 1)
        self.assertEqual(totals["unique_error_keys"], 1)
        self.assertEqual(aq.strict_exit_code(totals["errors_total"], True), 1)
        self.assertEqual(aq.strict_exit_code(totals["errors_total"], False), 0)
        self.assertEqual(aq.strict_exit_code(0, True), 0)

    def test_warning_and_style_do_not_fail_strict(self) -> None:
        totals = aq.summarize_totals(
            [("IDENTIK EN=ID (tidak diterjemahkan)",
              [("Core", "Steam", "Steam Workshop", "Steam Workshop")],
              "warning"),
             ("'akan' tanpa futur EN",
              [("Core", "Akan", "It will rain.", "Hujan akan turun.")],
              "style")],
            [])
        self.assertEqual(totals["errors_total"], 0)
        self.assertEqual(aq.strict_exit_code(totals["errors_total"], True), 0)

    def test_totals_equation_and_unique_keys(self) -> None:
        categories = [
            ("E1", [("Core", "A", "e", "i"), ("Core", "B", "e", "i")], "error"),
            ("E2", [("Core", "A", "e", "i")], "error"),  # key A dobel antar-kategori
            ("W1", [("Core", "C", "e", "i")], "warning"),
            ("S1", [("Core", "D", "e", "i"), ("Core", "E", "e", "i"),
                    ("Core", "F", "e", "i")], "style"),
        ]
        inconsistent = [
            {"en": "x", "variants": {"v1": 1, "v2": 1},
             "keys": {"v1": ["Core/C"], "v2": ["Core/G"]}},  # C tumpang tindih dgn W1
        ]
        totals = aq.summarize_totals(categories, inconsistent)
        self.assertEqual(totals["errors_total"], 3)
        self.assertEqual(totals["warnings_total"], 2)  # 1 item W1 + 1 grup
        self.assertEqual(totals["style_total"], 3)
        self.assertEqual(
            totals["combined_total"],
            totals["errors_total"] + totals["warnings_total"]
            + totals["style_total"])
        self.assertEqual(totals["unique_error_keys"], 2)  # A, B (A sekali)
        self.assertEqual(totals["unique_warning_keys"], 2)  # C, G (C sekali)
        self.assertEqual(totals["inconsistency_group_count"], 1)


class TestQualityGateCli(unittest.TestCase):
    """CLI asli lewat subprocess pada korpus sintetis di direktori sementara.

    Script disalin ke sandbox agar ROOT hasil turunannya menunjuk korpus
    uji, bukan repo proyek. Tidak ada file repo yang ditulis.
    """

    def _write_xml(self, path: str, entries: dict[str, str]) -> None:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        body = "\n".join(
            f"  <{key}>{escape(text)}</{key}>"
            for key, text in entries.items())
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("<?xml version='1.0' encoding='utf-8'?>\n"
                     "<LanguageData>\n" + body + "\n</LanguageData>\n")

    def _run_cli(self, en_entries, id_entries):
        with tempfile.TemporaryDirectory() as tmp:
            script_dst = os.path.join(tmp, "tools", "audit_quality.py")
            os.makedirs(os.path.dirname(script_dst))
            shutil.copyfile(
                os.path.join(_HERE, "audit_quality.py"), script_dst)
            en_src = os.path.join(tmp, "en_source")
            os.makedirs(os.path.join(en_src, "Core", "Defs"))
            self._write_xml(
                os.path.join(en_src, "Core/Languages/English/Keyed/Test.xml"),
                en_entries)
            self._write_xml(
                os.path.join(tmp, "Core/Keyed/Test.xml"), id_entries)
            out_json = os.path.join(tmp, "out.json")
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
            proc = subprocess.run(
                [sys.executable, script_dst, en_src,
                 "--strict", "--out", out_json],
                capture_output=True, text=True, env=env)
            with open(out_json, encoding="utf-8") as fh:
                data = json.load(fh)
            return proc, data

    _CLEAN_EN = {"Clean": "Good morning.",
                 "AkanStyle": "You lose power every day."}
    _CLEAN_ID = {"Clean": "Selamat pagi.",
                 "AkanStyle": "Anda akan kehilangan daya setiap hari."}

    def test_cli_no_error_strict_exit_zero(self) -> None:
        proc, data = self._run_cli(self._CLEAN_EN, self._CLEAN_ID)
        self.assertEqual(proc.stderr, "")
        self.assertIn("ERROR: 0 [ERROR]", proc.stdout)
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(data["errors_total"], 0)
        self.assertEqual(data["style_total"], 1)

    def test_cli_warning_style_only_exit_zero(self) -> None:
        en = dict(self._CLEAN_EN)
        en.update({
            "SteamWorkshop": "Steam Workshop",
            "TileA": "This tile is very impassable indeed.",
            "TileB": "This tile is very impassable indeed.",
        })
        idn = dict(self._CLEAN_ID)
        idn.update({
            "SteamWorkshop": "Steam Workshop",
            "TileA": "Petak ini tidak dapat dilalui sama sekali.",
            "TileB": "Petak ini tidak dapat dilewati sama sekali.",
        })
        proc, data = self._run_cli(en, idn)
        self.assertEqual(proc.stderr, "")
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(data["errors_total"], 0)
        self.assertEqual(data["warnings_total"], 2)  # 1 identik + 1 grup
        self.assertEqual(data["style_total"], 3)
        self.assertEqual(
            data["combined_total"],
            data["errors_total"] + data["warnings_total"]
            + data["style_total"])
        # Field kanonis JSON dan alias deprecated lama: nilai identik,
        # dan jumlah grup (1) terpisah dari jumlah key unik warning (3).
        self.assertEqual(data["inconsistency_group_count"], 1)
        self.assertEqual(
            data["inconsistent_group_count"],
            data["inconsistency_group_count"])
        self.assertEqual(data["unique_warning_keys"], 3)

    def test_cli_one_real_error_exit_nonzero(self) -> None:
        en = dict(self._CLEAN_EN)
        en["EngError"] = "You can do this well."
        idn = dict(self._CLEAN_ID)
        idn["EngError"] = "You can do this dengan baik."
        proc, data = self._run_cli(en, idn)
        self.assertEqual(proc.stderr, "")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("ERROR: 1 [ERROR]", proc.stdout)
        self.assertEqual(data["errors_total"], 1)
        self.assertEqual(data["unique_error_keys"], 1)
        error_keys = [ex["key"] for cat in data["categories"]
                      if cat["kind"] == "error" for ex in cat["examples"]]
        self.assertIn("EngError", error_keys)


if __name__ == "__main__":
    unittest.main(verbosity=2)
