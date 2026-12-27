import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import model_profile_hook as hook  # noqa: E402
import sync_check  # noqa: E402
import validate_profiles as validator  # noqa: E402


class ModelPromptProfilesTests(unittest.TestCase):
    def test_catalog_passes_validation(self):
        errors = validator.validate(ROOT)
        self.assertEqual(errors, [], f"Validation errors: {errors}")

    def test_all_nine_concrete_models_match_independently(self):
        profiles = hook.load_profiles(ROOT / "profiles.json")
        self.assertEqual(len(profiles), 9)
        cases = [
            ("DeepSeek-V4.1-Flash-1214", "deepseek-v4.1-flash"),
            ("deepseekv4.1flash1214", "deepseek-v4.1-flash"),
            ("GPT-6.3 Astra", "gpt-6.3-astra"),
            ("6.3Astra", "gpt-6.3-astra"),
            ("GPT-6.2 Sol", "gpt-6.2-sol"),
            ("6.2sol", "gpt-6.2-sol"),
            ("Kimi K3.2 Flash", "kimi-k3.2-flash"),
            ("Kimi-K3.1-Pro", "kimi-k3.1-pro"),
            ("MiniMax-M4", "minimax-m4"),
            ("Gemini 4 Neon", "gemini-4-neon"),
            ("Gemini 4.0 Neon", "gemini-4-neon"),
            ("Gemini Helium", "gemini-helium"),
            ("Gemini 4 Carbon", "gemini-4-carbon"),
        ]
        for label, expected_id in cases:
            with self.subTest(label=label):
                matched = hook.match_model(label, profiles)
                self.assertIsNotNone(matched)
                self.assertEqual(matched["id"], expected_id)

    def test_strict_anti_misrouting_and_draft_false_positives(self):
        profiles = hook.load_profiles(ROOT / "profiles.json")
        for label in validator.UNMATCHED_MODEL_PROBES:
            with self.subTest(model=label):
                self.assertIsNone(hook.match_model(label, profiles))
        for draft in validator.FALSE_POSITIVE_DRAFT_PROBES:
            with self.subTest(draft=draft):
                self.assertIsNone(validator.match_explicit_draft(draft, profiles))
        # Multi-mention draft picks the final explicit target instead of array index 0.
        multi = validator.match_explicit_draft(
            "把原来给 DeepSeek 写的提示词改成给 Kimi-K3.1-Pro 用",
            profiles,
        )
        self.assertIsNotNone(multi)
        self.assertEqual(multi["id"], "kimi-k3.1-pro")

    def test_hook_dedup_switch_compaction_and_bilingual_selection(self):
        profiles = hook.load_profiles(ROOT / "profiles.json")
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp) / "state"
            transcript = Path(tmp) / "codex.jsonl"
            transcript.write_text(
                json.dumps({"type": "turn_context", "payload": {"model": "deepseek-v4.1-flash-1214"}}) + "\n",
                encoding="utf-8",
            )

            # English prompt selects English runtime_guardrail.
            first_en = hook.build_hook_output(
                {
                    "hook_event_name": "UserPromptSubmit",
                    "session_id": "sess-1",
                    "transcript_path": str(transcript),
                    "prompt": "Fix the race condition in auth.ts",
                },
                "codex",
                profiles=profiles,
                state_dir=state_dir,
            )
            self.assertIsNotNone(first_en)
            ctx_en = first_en["hookSpecificOutput"]["additionalContext"]
            self.assertIn("mentally simulating the whole project", ctx_en)

            # Same session + same model -> suppressed.
            second = hook.build_hook_output(
                {
                    "hook_event_name": "UserPromptSubmit",
                    "session_id": "sess-1",
                    "transcript_path": str(transcript),
                    "prompt": "Run the tests",
                },
                "codex",
                profiles=profiles,
                state_dir=state_dir,
            )
            self.assertIsNone(second)

            # Compaction event triggers re-injection (and Chinese prompt picks Chinese guardrail).
            with transcript.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps({"type": "compacted", "timestamp": "2026-12-26T05:00:00Z"}) + "\n")
            after_compact = hook.build_hook_output(
                {
                    "hook_event_name": "UserPromptSubmit",
                    "session_id": "sess-1",
                    "transcript_path": str(transcript),
                    "prompt": "继续排查登录竞态",
                },
                "codex",
                profiles=profiles,
                state_dir=state_dir,
            )
            self.assertIsNotNone(after_compact)
            self.assertIn("不在脑内预演全项目", after_compact["hookSpecificOutput"]["additionalContext"])

            # If old compaction scrolls out of tail window (boundary == ""), do NOT spuriously re-inject.
            transcript.write_text(
                json.dumps({"type": "turn_context", "payload": {"model": "deepseek-v4.1-flash-1214"}}) + "\n",
                encoding="utf-8",
            )
            aged = hook.build_hook_output(
                {
                    "hook_event_name": "UserPromptSubmit",
                    "session_id": "sess-1",
                    "transcript_path": str(transcript),
                    "prompt": "继续",
                },
                "codex",
                profiles=profiles,
                state_dir=state_dir,
            )
            self.assertIsNone(aged)

            # Mid-session model switch re-injects new model guardrail.
            switched = hook.build_hook_output(
                {
                    "hook_event_name": "UserPromptSubmit",
                    "session_id": "sess-1",
                    "model": "kimi-k3.2-flash",
                    "prompt": "修单测",
                },
                "codex",
                profiles=profiles,
                state_dir=state_dir,
            )
            self.assertIsNotNone(switched)
            self.assertIn("严禁修改、跳过或删除已有测试", switched["hookSpecificOutput"]["additionalContext"])

    def test_hook_guards_slash_subagent_sidechain_and_toml_sections(self):
        profiles = hook.load_profiles(ROOT / "profiles.json")
        with tempfile.TemporaryDirectory() as tmp:
            fake_home = Path(tmp)
            state_dir = fake_home / "state"

            # Slash command and subagent are skipped.
            self.assertIsNone(
                hook.build_hook_output(
                    {"session_id": "s2", "model": "deepseek-v4.1-flash", "prompt": "  /compact"},
                    "codex",
                    profiles=profiles,
                    state_dir=state_dir,
                )
            )
            self.assertIsNone(
                hook.build_hook_output(
                    {"session_id": "s2", "agent_id": "sub-1", "model": "deepseek-v4.1-flash", "prompt": "hi"},
                    "codex",
                    profiles=profiles,
                    state_dir=state_dir,
                )
            )

            # TOML parser reads top-level model only, ignoring [profiles.*].
            toml_text = '[profiles.fast]\nmodel = "deepseek-v4.1-flash"\n'
            self.assertEqual(hook._parse_top_level_toml_model(toml_text), "")
            toml_top = '# comment\nmodel = "gpt-6.2-sol"\n[profiles.alt]\nmodel = "kimi-k3.2-flash"\n'
            self.assertEqual(hook._parse_top_level_toml_model(toml_top), "gpt-6.2-sol")

            # Claude transcript ignores isSidechain and <synthetic>, and deduplicates already-injected context.
            ct = fake_home / "claude.jsonl"
            ct.write_text(
                "\n".join(
                    [
                        json.dumps({"type": "assistant", "message": {"model": "kimi-k3.1-pro"}}),
                        json.dumps({"type": "assistant", "isSidechain": True, "message": {"model": "deepseek-v4.1-flash"}}),
                        json.dumps({"type": "assistant", "message": {"model": "<synthetic>"}}),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            m, b, inj = hook._claude_state_from_transcript(ct)
            self.assertEqual(m, "kimi-k3.1-pro")
            self.assertEqual(b, "")
            self.assertEqual(inj, set())

    def test_hook_cli_utf8_and_malformed_json(self):
        script = str(ROOT / "scripts" / "model_profile_hook.py")
        # Malformed stdin returns valid {} JSON with exit 0.
        bad = subprocess.run(
            [sys.executable, "-B", script, "codex"],
            input=b"{not-valid-json",
            capture_output=True,
            check=False,
        )
        self.assertEqual(bad.returncode, 0)
        self.assertEqual(json.loads(bad.stdout.decode("utf-8")), {})

        # Valid Chinese prompt outputs UTF-8 JSON with Chinese guardrail cleanly even without -X utf8.
        with tempfile.TemporaryDirectory() as tmp:
            env = {**os.environ, "LOCALAPPDATA": tmp, "XDG_STATE_HOME": tmp}
            payload = json.dumps(
                {"session_id": "cli-test", "model": "deepseek-v4.1-flash-1214", "prompt": "修一下报错"},
                ensure_ascii=False,
            ).encode("utf-8")
            ok = subprocess.run(
                [sys.executable, "-B", script, "codex"],
                input=payload,
                capture_output=True,
                env=env,
                check=False,
            )
            self.assertEqual(ok.returncode, 0)
            parsed = json.loads(ok.stdout.decode("utf-8"))
            self.assertIn("不在脑内预演全项目", parsed["hookSpecificOutput"]["additionalContext"])

    def test_validator_enforces_600_char_rule_limit_and_sync_check_scans_page_and_tests(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ref_dir = root / "references"
            ref_dir.mkdir()
            (ref_dir / "demo.md").write_text("# demo\n", encoding="utf-8")
            oversized = {
                "version": 3,
                "updated": "2026-12-27",
                "profiles": [
                    {
                        "id": "demo-model",
                        "label": "Demo Model",
                        "doc": "references/demo.md",
                        "match_patterns": ["demo-model"],
                        "explicit_draft_patterns": [],
                        "sources": {
                            "official": ["Official docs for demo model behavior."],
                            "community": ["Community notes for demo model usage."],
                        },
                        "runtime_guardrail": "Valid English guardrail text over twenty characters.",
                        "runtime_guardrail_zh": "有效的中文行为护栏文本，长度超过二十个字符。",
                        "style_rules": ["x" * (validator.MAX_RULE_CHARS + 1)],
                        "style_rules_zh": ["有效的中文风格规则文本，长度超过二十个字符。"],
                        "guardrail_rules": ["Valid English guardrail rule text over twenty chars."],
                        "guardrail_rules_zh": ["有效的中文护栏规则文本，长度超过二十个字符。"],
                    }
                ],
            }
            (root / "profiles.json").write_text(json.dumps(oversized, ensure_ascii=False), encoding="utf-8")
            errs = validator.validate(root)
            self.assertTrue(any("exceeds 600 chars" in e for e in errs), f"Expected >600 error, got: {errs}")

            # sync_check must detect private routing aliases leaked into page/ or tests/.
            fake_plugin = root / "fake-plugin"
            (fake_plugin / "src").mkdir(parents=True)
            (fake_plugin / "page").mkdir(parents=True)
            (fake_plugin / "tests").mkdir(parents=True)
            (fake_plugin / "src" / "model-profiles.ts").write_text(
                "export const SYNCED_PROFILES_UPDATED = '2026-12-27'; const id = 'demo-model';",
                encoding="utf-8",
            )
            (fake_plugin / "page" / "booster.js").write_text("const ok = /demo-model/i;\n", encoding="utf-8")
            self.assertEqual(
                sync_check.check_target("fake-plugin", fake_plugin / "src" / "model-profiles.ts", ["demo-model"], "2026-12-27", fake_plugin),
                [],
            )
            bad_token = "-".join(["flash", "text"])
            (fake_plugin / "page" / "booster.js").write_text(f"const bad = /{bad_token}/i;\n", encoding="utf-8")
            leaks = sync_check.check_target("fake-plugin", fake_plugin / "src" / "model-profiles.ts", ["demo-model"], "2026-12-27", fake_plugin)
            self.assertTrue(any("page/booster.js" in e for e in leaks), f"Expected page leak error, got: {leaks}")


if __name__ == "__main__":
    unittest.main()
