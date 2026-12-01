#!/usr/bin/env python3
"""#183 SoT 生成器单测（不跑管线、不改注解）。"""
import importlib.util
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD = os.path.join(ROOT, "tools", "sot", "generate.py")


def load_mod():
    spec = importlib.util.spec_from_file_location("sot_generate", MOD)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class SoTGeneratorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = load_mod()
        skip, funcs, methods, dom, imported = cls.m.load_inputs()
        cls.gen = cls.m.Generator(skip, funcs, methods, dom, imported, cls.m.decomp_index())
        cls.m.gen = cls.gen
        cls.ents = cls.m.collect_entities(cls.gen)
        cls.rows = cls.m.build_rows(cls.ents)
        cls.by = {r["va"]: r for r in cls.rows}

    def test_first_fixture_011ba0_falls_to_game_logic(self):
        """#180 反例：0x00411ba0 在纯判定链落 game_logic（空体覆盖是后置事实层）。"""
        _, _, _, _, hits = self.gen.decide("~PalScriptBlendTimer", "PalScriptBlendTimer",
                                           self.ents["0x00411ba0"]["entries"])
        self.assertEqual(hits[-1], (3, "game_logic"))
        row = self.by["0x00411ba0"]
        self.assertEqual(row["sot_decision"], "exclude")
        self.assertEqual(row["sot_reason"], "EMPTY_BODY")  # 无 decomp 体 → 现状也不发射

    def test_varargs_conflict_is_validator_not_decision(self):
        """0x00540b20：varargs 只让 check 豁免，不改变 SoT 决策（NEEDS_PROBE 优先）。"""
        row = self.by["0x00540b20"]
        self.assertEqual(row["sot_decision"], "exclude")
        self.assertIn(row["sot_reason"], ("CRT_RUNTIME", "NEEDS_PROBE"))
        self.assertNotIn("varargs", json.dumps(row["rule_hits"]))

    def test_layers_closed(self):
        """每行 layer 属于四层之一；decision 只用 decompile/exclude。"""
        ok_layers = {"domain", "override", "relation", "decision"}
        for r in self.rows:
            self.assertIn(r["layer"], ok_layers, r["va"])
            self.assertIn(r["sot_decision"], ("decompile", "exclude"), r["va"])
            self.assertTrue(r["rule_hits"], r["va"])

    def test_risk_zone_counts(self):
        skip, funcs, methods, dom, imported = self.m.load_inputs()
        z = self.m.risk_zones(skip, funcs, methods)
        self.assertEqual(z["counts"]["skip_x_structs"], 64)
        self.assertEqual(z["counts"]["skip_x_functions"], 23)
        self.assertEqual(z["counts"]["decl_x_type_skip"], 10)

    def test_decision_agree_bool_multiplied(self):
        """等价性必须是两个布尔相乘；no_corpus 只进 ③ 且带原因。"""
        for r in self.rows:
            self.assertIsInstance(r["decision_agree"], bool)
            self.assertEqual(r["decision_agree"],
                             (r["sot_decision"] == "decompile") == bool(r["current_emitted"]))
            if r["agree"] == "n/a":
                self.assertIn(r["na_reason"], ("no_corpus", "not_in_emit_space"), r["va"])

    def test_rows_equal_entity_universe(self):
        self.assertEqual(len(self.rows), len(self.ents))
        self.assertEqual(len({r["va"] for r in self.rows}), len(self.rows))

    def test_no_pipeline_mutation(self):
        """本卡只新增 tools/sot/；pipeline 源码零 diff（日志也应在跑前干净）。"""
        import subprocess
        gs = subprocess.run(["git", "status", "--porcelain", "pipeline/"],
                            cwd=ROOT, capture_output=True, text=True).stdout.strip()
        self.assertEqual(gs, "")


if __name__ == "__main__":
    unittest.main()
