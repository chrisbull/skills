import json
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
PACK = ROOT / 'plugins/mega-pack/runtime/pack.py'

# Realistic requests, each with the domain it must route to. Keep adding a line when a request is missed.
CASES = [
    ('infrastructure', 'set up a CI pipeline'), ('infrastructure', 'deploy a container to production'),
    ('infrastructure', 'diagnose a failing service'), ('infrastructure', 'roll back a bad deploy'),
    ('infrastructure', 'set up GitHub Actions'), ('infrastructure', 'incident is down'),
    ('business', 'price my SaaS'), ('business', 'pricing strategy for my startup'),
    ('business', 'find my target market size'), ('business', 'go-to-market plan'),
    ('review', 'review this pull request diff'), ('review', 'check my code for regressions'),
    ('writing', 'draft a blog post'), ('writing', 'write release notes'), ('writing', 'improve this interface copy'),
    ('testing', 'write a test suite'), ('testing', 'why is my test flaky'), ('testing', 'browser QA of the checkout'),
    ('design', 'define the visual direction for the homepage'), ('design', 'choose a colour palette'),
    ('frontend', 'build a React form'), ('frontend', 'make this page accessible'),
    ('mobile', 'build a SwiftUI screen'), ('mobile', 'fix this Expo gesture'),
    ('data', 'design a database schema migration'), ('data', 'optimize this SQL join'),
    ('security', 'security access controls'), ('security', 'review auth for data leaks'),
    ('finance', 'cash runway forecast'), ('finance', 'value this company with a DCF'),
    ('research', 'research competitors'), ('research', 'verify this claim with sources'),
    ('media', 'plan a video storyboard'), ('media', 'add captions to my video'),
    ('product', 'define MVP scope'), ('product', 'write acceptance criteria'),
    ('productivity', 'organize my tasks'), ('productivity', 'summarise meeting decisions'),
    ('ai', 'improve my prompt for RAG'), ('ai', 'reduce inference cost'),
    ('architecture', 'decide the service boundaries'), ('architecture', 'write an ADR'),
    ('agents', 'set up agent handoffs'), ('agents', 'design parallel agent work'),
    ('agents', 'create a Cursor project rule for migrations'),
    ('automation', 'schedule a recurring job'), ('automation', 'set up webhooks'),
    ('automation', 'keep this session cache warm while I am away'),
    ('backend', 'build a REST API with pagination'), ('backend', 'add idempotency to an endpoint'),
    ('build', 'implement this feature'), ('build', 'fix this build failure'),
    ('tools', 'choose a CLI'), ('tools', 'check my tool exports'),
]

# Own skills: each request must return the named skill in `own_skills`.
OWN_CASES = [
    ('pixel-audit', 'review my CSS for accessibility'), ('pixel-audit', 'check the rendered page after my React change'),
    ('prompt-rewriter', 'rewrite my prompt'), ('prompt-rewriter', 'improve this prompt'),
    ('one-at-a-time-questions', 'ask me questions one at a time'),
    ('continuous-learning', 'save this lesson for later'),
    ('agent-harness-tuner', 'tune my agent harness'),
    ('crawl4ai-setup', 'set up crawl4ai'),
    ('create-rule', 'create a Cursor project rule for migrations'),
    ('create-rule', 'scope a .cursor/rules/queries.mdc file to our reports'),
    ('create-rule', 'write a rule for Cursor'),
    ('darkmatter-ui', 'install darkmatter ui blocks'),
    ('skill-finder', 'find me a skill for PDFs'),
    ('claude-md-improver', 'improve my CLAUDE.md'),
    ('frontend-design', 'make a distinctive UI design'),
    ('skill-catalog-build', 'build the skill catalog'),
    ('skill-catalog-tune', 'tune the skill catalog'),
    ('git-workflow', 'explain merge vs rebase for our feature branch'),
    ('brownfield-retrospective', 'run a brownfield retrospective on this inherited codebase'),
    ('rules-distill', 'distill rules from these skills into a rule file'),
    ('opensource-pipeline', 'prepare this private project for open source'),
    ('project-guidelines-example', 'show me the project guidelines example template'),
    ('platform-factory', 'build a deterministic OCI image with SBOM evidence'),
    ('inventory-demand-planning', 'set safety stock and reorder points for our stores'),
    ('production-scheduling', 'improve job sequencing and line balancing for our plant'),
    ('project-flow-ops', 'triage the GitHub issues and link them to Linear'),
    ('recursive-decision-ledger', 'run recursive prompting with an append-only decision ledger'),
    ('baoyu-infographic', 'make an infographic of our quarterly numbers'),
    ('email-inbox-triage', 'triage my inbox and draft replies'),
    ('doc-maintenance', 'keep the docs current after this refactor'),
    ('release-changelog', 'write the changelog for this release'),
    ('release-announcement', 'write a release announcement for version two'),
    ('simplified-english', 'write these instructions in simplified english'),
    ('antislop', 'remove ai slop from this landing page copy'),
    ('antislop-human', 'run the contrast checker on this page'),
    ('improve-animations', 'audit the animations in this app and plan fixes'),
    ('remove-animations', 'remove unnecessary animations from this screen'),
    ('whats-next', 'what should I focus on next for the startup'),
    ('minimalist-skill', 'design this screen in the minimalist style'),
    ('keep-warm', 'keep this session cache warm while I am away'),
    ('keep-warm', 'keep my session’s prompt cache warm'),
    ('keep-warm', '/mega-pack:keep-warm status'),
    ('split-to-prs', 'split this branch into small reviewable PRs'),
    ('productivity-review', 'review my todoist productivity for the last week'),
]


# Sample requests for the five families added in 0.13.0. Each must route to its domain, and its
# section must be the first playbook match inside that domain.
FAMILY_CASES = [
    ('motion:explainer-video', 'media', 'make a narrated explainer video'),
    ('motion:manim', 'media', 'explain a formula in a manim video'),
    ('motion:map-animation', 'media', 'map animation with routes and pins'),
    ('motion:caption-animation', 'media', 'caption a voiceover clip for a muted video feed'),
    ('craft:after-effects', 'media', 'after effects video export with alpha'),
    ('craft:remotion-video', 'media', 'build a remotion react video composition'),
    ('craft:javascript-animation', 'frontend', 'canvas animation drawn in html with no assets'),
    ('craft:beat-sync-editing', 'media', 'beat sync editing for a music video'),
    ('webmotion:accessible-animation', 'frontend', 'accessible animation with reduced motion for a web page'),
    ('webmotion:gsap-web', 'frontend', 'scroll animation with GSAP in a web page'),
    ('webmotion:threejs-animation', 'frontend', 'dispose three.js scenes in a web app'),
    ('webmotion:motion-pricing', 'business', 'pricing for my motion project'),
    ('webmotion:glassmorphism', 'design', 'homepage design with glassmorphism surfaces'),
    ('hundredx:100x', 'agents', 'run a 100x agent build from a brief'),
    ('hundredx:100x-overnight', 'agents', 'run several agent briefs overnight'),
    ('hundredx:100x-bakeoff', 'agents', 'bake-off test whether the agent skill beats no skill'),
    ('visual:state-machine', 'design', 'visual design of a state machine walked from the code'),
    ('visual:diff-review', 'review', 'code review of a diff with a visual page'),
    ('visual:generate-slides', 'media', 'make a slide deck video from a source document'),
]


class RoutingCoverage(unittest.TestCase):
    def test_realistic_requests_reach_their_domain(self):
        misses = []
        for domain, request in CASES:
            out = subprocess.run([sys.executable, str(PACK), 'route', '--', request],
                                 capture_output=True, text=True, check=True).stdout
            if domain not in json.loads(out).get('domains', []):
                misses.append((request, domain))
        self.assertEqual(misses, [])

    def test_family_sections_are_returned_in_their_domain(self):
        misses = []
        for alias, domain, request in FAMILY_CASES:
            routed = json.loads(subprocess.run([sys.executable, str(PACK), 'route', '--', request],
                                               capture_output=True, text=True, check=True).stdout)
            found = json.loads(subprocess.run([sys.executable, str(PACK), 'playbook', '--domain', domain, '--', request],
                                              capture_output=True, text=True, check=True).stdout)
            if domain not in routed.get('domains', []) or [m['id'] for m in found['matches']][:1] != [alias]:
                misses.append((request, alias))
        self.assertEqual(misses, [])

    def test_css_cursor_is_a_property_not_an_editor(self):
        for request in ('fix CSS cursor rules for disabled buttons', 'fix cursor rules for disabled buttons in CSS',
                        'update the CSS default cursor rule'):
            with self.subTest(request=request):
                output = subprocess.run([sys.executable, str(PACK), 'route', '--', request],
                                        capture_output=True, text=True, check=True).stdout
                routed = json.loads(output)
                self.assertNotIn('create-rule', routed['own_skills'])
                self.assertEqual(routed['domains'], ['frontend'])

    def test_explicit_cursor_project_rules_survive_css_context(self):
        for request in ('write a Cursor rule for CSS conventions', 'create a Cursor project rule for CSS', 'update the CSS .cursor/rules/buttons.mdc file',
                        'edit .cursor/rules/ for CSS selectors', 'fix CSS cursor rules, then write a Cursor rule'):
            with self.subTest(request=request):
                output = subprocess.run([sys.executable, str(PACK), 'route', '--', request],
                                        capture_output=True, text=True, check=True).stdout
                routed = json.loads(output)
                self.assertIn('create-rule', routed['own_skills'])
                self.assertIn('agents', routed['domains'])

    def test_own_skill_near_misses(self):
        for text in ('fix cursor pagination', 'create a firewall rule', 'skip Cursor rules',
                     'distill these rules into a rule file', 'fix the HTTP keep-alive timer',
                     'keep warm after winter workouts', 'do not keep this session cache warm'):
            out = subprocess.run([sys.executable, str(PACK), 'route', '--', text],
                                 capture_output=True, text=True, check=True).stdout
            self.assertFalse({'create-rule', 'keep-warm'}.intersection(json.loads(out)['own_skills']), text)

    def test_own_skills_are_routed(self):
        misses = []
        for skill, request in OWN_CASES:
            out = subprocess.run([sys.executable, str(PACK), 'route', '--', request],
                                 capture_output=True, text=True, check=True).stdout
            if skill not in json.loads(out).get('own_skills', []):
                misses.append((request, skill))
        self.assertEqual(misses, [])


if __name__ == '__main__':
    unittest.main()
