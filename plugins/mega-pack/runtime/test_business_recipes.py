"""Exercise the forms a reader can actually retrieve, without an installed skill tree."""
import re
import unittest
from unittest.mock import patch

import pack


class BusinessRecipes(unittest.TestCase):
    def recipe(self, name):
        with patch.object(pack, 'policy', return_value=(set(), set(), set(), set())):
            result = pack.playbook('webmotion:' + name, show=True)
        self.assertEqual(result['status'], 'matched')
        return result['content']

    def form(self, body, title):
        blocks = re.findall(r'^```(?:text)?\n(.*?)\n```$', body, re.M | re.S)
        found = [block for block in blocks if block.startswith(title)]
        self.assertEqual(len(found), 1, f'Expected one reusable {title} form')
        return found[0]

    def test_intake_questions_cover_the_signoff_fields(self):
        body = self.recipe('creative-brief')
        email = self.form(body, 'Subject:')
        brief = self.form(body, 'BRIEF')
        for form in (email, brief):
            rows = re.findall(r'^(\d+)\. (.+)$', form, re.M)
            self.assertEqual([int(i) for i, _ in rows], list(range(1, 12)))
            if form == email:
                self.assertTrue(all('?' in line for _, line in rows))
        for field in ('proof', 'but not', 'assumption', 'approved by'):
            self.assertIn(field, brief.lower())
        self.assertIn('anti-reference', body.lower())
        self.assertNotRegex(body.lower(), r'(?:prevent|avoid|eliminate|resolve|settle)\w* [^.\n]{0,65}(?:revision|tone argument)|(?:most|\d+%).{0,20}tone revision')

    def test_short_message_decision_keeps_only_the_winner_in_the_brief(self):
        body = self.recipe('creative-brief')
        register = self.form(body, 'MESSAGE REGISTER')
        card = self.form(body, 'MESSAGE DECISION')
        for field in ('[claim]', '[rank]', '[evidence]', '[future asset]', '[approver]', '[date]'):
            self.assertIn(field, register)
        for field in ('[output ID]', '[version]', '[objection]', '[one sentence]', '[proof]',
                      '[action]', '[voice] but not [boundary]', '[approver]', '[date]'):
            self.assertIn(field, card)
        self.assertEqual(card.count('[one sentence]'), 1)
        self.assertNotRegex(card.lower(), r'runner.up|backlog|future asset|\[rank\]')
        self.assertIn('not a measured rate', card)
        self.assertIn('HOLD', card)
        # Filled-in copy replaces placeholders. Approval conditions must survive that edit.
        for template in (card, self.form(body, 'BRIEF')):
            rule = next((l for l in template.splitlines() if l.startswith('Approval rule:')), '')
            self.assertIn('exactly one sentence', rule)
            self.assertIn('one claim', rule)
            self.assertNotIn('[', rule)

    def test_measure_late_changes_against_a_comparable_sample(self):
        text = self.recipe('creative-brief')
        for part in ('late tone notes per deliverable', 'same approval stage', 'not a measured rate', 'new direction'):
            self.assertIn(part, text)

    def test_tone_decisions_use_the_signed_examples_and_scope(self):
        body = self.recipe('creative-brief')
        approval = next(line for line in body.splitlines() if 'Tone sign-off:' in line)
        for field in ('[brief version]', '[output ID]', '[example]', '[counterexample]', '[approver]', '[date]'):
            self.assertIn(field, approval)
        # A delivery defect and a decision to change the brief are not the same request.
        decisions = re.findall(r'^\| ([^|\n]+) \| ([^|\n]+) \|$', body.lower(), re.M)
        for condition, action in [('unsigned', 'hold'), ('breaks', 'correction'),
                                  ('within', 'round'), ('reverses', 'change order')]:
            with self.subTest(condition=condition):
                self.assertTrue(any(condition in note and action in result for note, result in decisions))

    def test_brief_handoffs_resolve_inside_the_pack(self):
        body = self.recipe('creative-brief')
        links = set(re.findall(r'`((?:craft|webmotion):[\w-]+)`', body))
        expected = {'webmotion:brand-motion-guidelines', 'webmotion:client-revisions',
                    'webmotion:motion-pricing', 'webmotion:video-delivery-specs',
                    'craft:motion-art-direction', 'craft:animation-principles'}
        self.assertFalse(expected - links, expected - links)
        with patch.object(pack, 'policy', return_value=(set(), set(), set(), set())):
            for alias in links:
                with self.subTest(alias=alias):
                    result = pack.playbook(alias, show=True)
                    self.assertEqual(result['status'], 'matched')
                    self.assertTrue(result['content'])

    def test_direct_delivery_lookup_carries_each_placement_through_to_handover(self):
        body = self.recipe('video-delivery-specs')
        row = self.form(body, 'DELIVERY ROW')
        manifest = self.form(body, 'HANDOVER')
        self.assertNotIn('webmotion:video-delivery-specs', body)
        for source in ('creative-brief', 'motion-pricing'):
            with self.subTest(source=source):
                handoff = self.recipe(source)
                self.assertIn('webmotion:video-delivery-specs', handoff)
                self.assertNotIn('DELIVERY ROW', handoff)
                self.assertNotIn('HANDOVER [', handoff)
        for form in (row, manifest):
            self.assertIn('[output ID]', form)
        for field in ('fps', 'scan', 'codec', 'bitrate', 'size', 'caption', 'safe', 'spec'):
            self.assertIn(field, row.lower())
        for field in ('version', 'licence', 'territory', 'expiry', 'source', 'qc'):
            self.assertIn(field, manifest.lower())
        for item in ('2.39:1', '9:16', '4:5', '1:1', 'R128', 'A/85', 'textless', 'relink'):
            self.assertIn(item, body)

    def test_broadcast_master_and_caption_carriage_are_separate_checks(self):
        body = self.recipe('video-delivery-specs')
        self.assertRegex(body, r'(?i)prefer ProRes 422 HQ (?:over|rather than) H\.264')
        self.assertRegex(body, r'(?i)provisional[^.\n]*90% title-safe')
        captions = next((line for line in body.splitlines() if 'caption carriage' in line.lower()), '')
        for term in ('.srt', '.vtt', 'sidecar', 'handover', 'station', 'embedded', 'decode', 'sync', 'unverified'):
            self.assertIn(term, captions.lower())

    def test_sow_excludes_additions_as_well_as_replacements(self):
        terms = self.form(self.recipe('client-revisions'), 'REVIEW TERMS')
        exclusions = ' '.join(terms.lower().split()).partition('excluded:')[2].partition('extra rounds')[0]
        for item in ('new assets', 'replacement assets', 'new scenes', 'added runtime',
                     'new aspect ratios', 'change order'):
            self.assertIn(item, exclusions)

    def test_revision_terms_and_log_keep_changes_separate(self):
        body = self.recipe('client-revisions')
        terms = self.form(body, 'REVIEW TERMS')
        log = self.form(body, 'ROUND LOG')
        for field in ('round', 'consolidated', 'written approval', 'pause', 'extra'):
            self.assertIn(field, terms.lower())
        for field in ('version', 'timecode', 'classification', 'approver', 'remaining'):
            self.assertIn(field, log.lower())
        messages = re.findall(r'^```text\nSubject: (.*?)\n```$', body, re.M | re.S)
        self.assertEqual(len(messages), 5)
        for message in messages:
            self.assertIn('[project]', message)
            self.assertIn('?', message)
        change = next(m for m in messages if 'change order' in m.splitlines()[0].lower())
        for field in ('[work]', '[fee]', '[new date]', 'approved', 'original'):
            self.assertIn(field, change.lower())

    def test_fixed_quote_is_separable_from_private_rate_card(self):
        body = self.recipe('motion-pricing')
        rate = self.form(body, 'RATE CARD')
        quote = self.form(body, 'FIXED QUOTE')
        for field in ('income', 'costs', 'billable days', 'currency', 'region'):
            self.assertIn(field, rate.lower())
        for field in ('valid', 'deliverable', 'round', 'rush', 'territory', 'renewal',
                      'tax', 'total', 'deposit', 'balance', 'cancellation', 'exclusions', 'accepted by'):
            self.assertIn(field, quote.lower())
        self.assertNotRegex(quote.lower(), r'day rate|/day|per day|billable|effort|margin|person.days|[0-9]+ days of work')

    def worked_estimate(self, scope):
        # Reconcile each estimate in isolation; one example must not stand in for the other.
        sections = re.split(r'^### ', self.recipe('motion-pricing'), flags=re.M)
        matches = [s for s in sections if scope in s.splitlines()[0].lower()]
        self.assertEqual(len(matches), 1, scope)
        body = matches[0]
        rows = re.findall(r'^\| [^|]+ \| ([\d.]+) \| £([\d,]+) \|$', body, re.M)
        self.assertGreaterEqual(len(rows), 8)
        days = sum(float(d) for d, _ in rows)
        self.assertEqual(days, 16)
        for d, fee in rows:
            self.assertEqual(float(d) * 600, int(fee.replace(',', '')))
        base = int(days * 600)
        self.assertIn(f'16 days × £600 = £{base:,}', body)
        return body, base

    def test_single_explainer_has_its_own_bottom_up_price_and_client_line(self):
        body, base = self.worked_estimate('single')
        for term in ('30 s', 'flat 2D', 'organic social', 'no rush', 'no usage uplift'):
            self.assertIn(term, body)
        self.assertNotRegex(body, r'(?im)^\| .*?(?:adaptation|cutdown|reframe|still|vertical edits)')
        client = next((line for line in body.splitlines() if line.startswith('> ')), '')
        self.assertIn(f'£{base:,}', client)
        self.assertIn('rounds', client)
        self.assertNotRegex(client, r'(?i)days|£600|/day|margin')

    def test_later_paid_use_checks_existing_rights_and_margin(self):
        body = self.recipe('motion-pricing')
        paragraph = next((line for line in body.splitlines() if 'later paid use' in line.lower()), '')
        for term in ('already', 'rights', 'broadcast', 'margin', 'clearance', 'written', '£450'):
            self.assertIn(term, paragraph.lower())
        self.assertNotRegex(body.lower(), r'(?:always|guaranteed to|will) lose(?:s)? money')

    def test_client_signoff_and_change_order_can_be_completed_without_a_second_template(self):
        quote = self.recipe('motion-pricing')
        margin = 9600 - 9300
        self.assertIn(f'£{margin} margin', quote)
        self.assertIn(f'£{450 - margin} loss', quote)
        self.assertIn('New total: £20,640', quote)
        for source, label in [('creative-brief', 'Tone sign-off:'),
                              ('brand-motion-guidelines', 'Product handoff:')]:
            with self.subTest(source=source):
                form = next((line for line in self.recipe(source).splitlines() if label in line), '')
                self.assertIn('[approver]', form)
                self.assertIn('[date]', form)

    def test_broadcast_options_reconcile_to_the_same_signed_scope(self):
        body = self.recipe('motion-pricing')
        signed, cost, clearance, crew = 9600, 9300, 450, 1200
        rights, rush = signed * 75 // 100, signed * 40 // 100
        # Each option replaces the original. Neither a rights fee nor a clearance is cumulative.
        rows = [line.split('|')[2:-1] for line in body.splitlines()
                if line.startswith('|') and line.count('|') == 6 and line.count('£') == 4]
        self.assertEqual(len(rows), 3)
        offers = set()
        for row in rows:
            fee, extra_cost, change, margin = (int(cell.replace('£', '').replace(',', '').replace('−', '-'))
                                               for cell in row)
            self.assertEqual(change, fee - signed - extra_cost)
            self.assertEqual(margin, signed - cost + change)
            offers.add((fee, extra_cost))
        self.assertEqual(offers, {(signed, clearance), (signed + rights, clearance),
                                  (signed + rights + rush, clearance + crew)})

    def test_change_order_credits_the_deposit_without_exposing_internal_costs(self):
        body = self.recipe('motion-pricing')
        order = next(line for line in body.splitlines() if 'New total:' in line)
        for field in ('[quote version]', '[output ID]', '[approver]', '[date]'):
            self.assertIn(field, order)
        fields = re.findall(r'(New total|Paid|Balance): £([\d,]+)', order)
        self.assertCountEqual([key for key, _ in fields], ['New total', 'Paid', 'Balance'])
        amounts = {key: int(value.replace(',', '')) for key, value in fields}
        self.assertEqual((amounts['New total'], amounts['Paid']), (20640, 4800))
        self.assertEqual(amounts['New total'] - amounts['Paid'], amounts['Balance'])
        self.assertNotRegex(order, r'(?i)day rate|/day|margin|£9,300|£1,200')

    def test_worked_quote_reconciles_labour_and_non_compounded_uplifts(self):
        body, base = self.worked_estimate('package')
        self.assertIn(f'£{base / ((30 + 3 * 6) / 60):,.0f}', body)
        for amount in (base * .40, base * .75, base * (1 + .40 + .75)):
            self.assertIn(f'£{amount:,.0f}', body)

    def test_brand_critique_replaces_vague_advice_with_numeric_rules(self):
        body = self.recipe('brand-motion-guidelines')
        critique = body.partition('### Worked critique')[2].partition('\n### ')[0]
        for phrase in ('no named tokens', 'entrance', 'exit', 'one numeric rule per principle',
                       'duration-base', 'ease-decelerate', 'duration-fast', 'ease-accelerate'):
            self.assertIn(phrase, critique.lower())
        principles = body.partition('### 1. Make principles testable')[2].partition('\n### ')[0]
        rules = [line for line in principles.splitlines() if line.startswith('- **')]
        self.assertTrue(3 <= len(rules) <= 5)
        for rule in rules:
            self.assertRegex(rule, r'\d+', rule)

    def test_brand_form_and_library_share_a_token_vocabulary(self):
        body = self.recipe('brand-motion-guidelines')
        form = self.form(body, 'MOTION STANDARD')
        self.assertEqual(re.findall(r'^(\d+)\. ', form, re.M), list('1234567'))
        for field in ('owner', 'version', 'logo', 'reduced motion', 'focus', 'never'):
            self.assertIn(field, form.lower())
        definitions = set(re.findall(r'^\| `([\w-]+)` \|', body, re.M))
        self.assertTrue({'duration-base', 'ease-decelerate', 'ease-accelerate',
                         'move-sm', 'move-md', 'move-lg', 'scale-enter', 'stagger-offset'} <= definitions)
        library = re.findall(r'^\| (?:Fade|Scale|Slide|Modal|Section|List)[^\n]*$', body, re.M)
        self.assertGreaterEqual(len(library), 6)
        for row in library:
            cells = row.split('|')[1:-1]
            self.assertEqual(len(cells), 4, row)
            for direction in cells[1:3]:
                tokens = set(re.findall(r'`([\w-]+)`', direction))
                self.assertTrue(tokens and tokens <= definitions, row)
            self.assertTrue(cells[3].strip(), row)
        self.assertIn('prefers-reduced-motion', body)


if __name__ == '__main__':
    unittest.main()
