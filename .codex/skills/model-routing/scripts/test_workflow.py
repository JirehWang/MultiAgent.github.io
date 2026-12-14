"""Read-only checks of repository routing contracts. Requires PyYAML."""
from pathlib import Path
import re
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[3]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8-sig")


policy = yaml.safe_load(read("skills/using-superpowers/agent-routing-rules.yaml"))



class Workflow(unittest.TestCase):
    def test_routes(self):
        nodes = {n["id"]: n["allowed_agents"] for n in policy["workflow_nodes"]}
        routes = {r["id"]: r["select"] for r in policy["route_rules"]}
        self.assertEqual(len(routes), len(policy["route_rules"]))
        self.assertEqual(routes["oss_research"]["primary"], "architect-deep")
        for route, selection in routes.items():
            with self.subTest(route=route):
                primary = selection["primary"]
                self.assertIn(primary, nodes[selection["workflow_node"]])
                for name in [primary, *selection.get("support", [])]:
                    self.assertTrue((ROOT / "skills" / name / "SKILL.md").is_file()
                                    or (ROOT / "agents" / (name + ".toml")).is_file(), name)

    def test_profiles(self):
        profile = policy["agent_profile_policy"]
        roles = set(re.findall(r"\| \x60([\w-]+)\x60 \|$", read("skills/model-routing/SKILL.md"), re.M))
        self.assertIn("project-delivery-governor", roles)
        for role in roles | {p.stem for p in (ROOT / "agents").glob("*.toml")}:
            path = ROOT / profile["selected_profile_reference"].format(role=role)
            if not path.is_file():
                path = ROOT / profile["missing_profile_sources"][role]
            self.assertTrue(path.is_file(), role)

    def test_guides(self):
        for entry, size in [("gsap-core", 8), ("codex-security", 10)]:
            path = ROOT / "skills" / entry / "SKILL.md"
            links = re.findall(r"\]\(([^)]+\.md)\)", read(path))
            self.assertEqual(len(set(links)), size)
            for link in links:
                self.assertTrue((path.parent / link).is_file(), link)


if __name__ == "__main__":
    unittest.main()
