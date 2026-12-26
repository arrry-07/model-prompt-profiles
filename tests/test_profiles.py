import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import model_profile_hook as hook  # noqa: E402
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
            ("Gemini Helium", "gemini-helium"),
            ("Gemini 4 Carbon", "gemini-4-carbon"),
        ]
        for label, expected_id in cases:
            with self.subTest(label=label):
                matched = hook.match_model(label, profiles)
                self.assertIsNotNone(matched)
                self.assertEqual(matched["id"], expected_id)

    def test_strict_anti_misrouting(self):
        profiles = hook.load_profiles(ROOT / "profiles.json")
        for label in ("GPT-5 Turbo", "gpt-5.1", "Gemini Hydrogen", "Codex", "Unknown Model"):
            with self.subTest(label=label):
                self.assertIsNone(hook.match_model(label, profiles))

    def test_hook_injects_once_per_session_and_reinjects_on_model_switch(self):
        profiles = hook.load_profiles(ROOT / "profiles.json")
        with tempfile.TemporaryDirectory() as tmp:
            state_dir = Path(tmp)
            first = hook.build_hook_output(
                {"session_id": "sess-1", "model": "deepseek-v4.1-flash-1214"},
                "codex",
                profiles=profiles,
                state_dir=state_dir,
            )
            self.assertIsNotNone(first)
            ctx = first["hookSpecificOutput"]["additionalContext"]
            self.assertIn("不要过度思考", ctx)

            # Same session + same model -> suppressed (no duplicate injection).
            second = hook.build_hook_output(
                {"session_id": "sess-1", "model": "deepseek-v4.1-flash-1214"},
                "codex",
                profiles=profiles,
                state_dir=state_dir,
            )
            self.assertIsNone(second)

            # Same session + switched model -> re-injects new concrete model's guardrail.
            switched = hook.build_hook_output(
                {"session_id": "sess-1", "model": "kimi-k3.2-flash"},
                "codex",
                profiles=profiles,
                state_dir=state_dir,
            )
            self.assertIsNotNone(switched)
            self.assertIn("严禁修改、跳过或删除已有测试", switched["hookSpecificOutput"]["additionalContext"])


if __name__ == "__main__":
    unittest.main()
