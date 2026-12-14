"""Check prediction, evidence and revision in the first lesson of the local preview."""
import json
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


root = Path(__file__).resolve().parents[1]
revision = json.loads((root / 'site/version.json').read_text(encoding='utf-8'))['reviewCandidate']
lesson = json.loads((root / 'src/redesign-r3/chapter1.json').read_text(encoding='utf-8'))[0]
assert lesson['stable_id'] == 'run'
prediction = 'print(8 + 6)\nprint(2 + 5)'
assert any(x['code'] == prediction and x['stdout'] == '14\n7\n' for x in lesson['examples'])

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.getenv('R3_BROWSER_CHANNEL'))
    for width in (320, 360, 393, 430, 768, 1280):
        page = browser.new_page(viewport={'width': width, 'height': 900})
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto((root / 'r3-build/index.html').as_uri())
        expect(page.locator('.brand')).to_contain_text(revision)
        page.locator('[data-track="python"]').click()
        expect(page.locator('#lesson h1')).to_have_text(lesson['title'])
        if width == 393:
            for key in ('print', 'environment', 'newline'):
                page.locator(f'#lesson-prose button[data-term="{key}"]').click()
                page.locator('#dict-body [data-dict-face="full"]').first.click()
                body = page.locator('#dict-body')
                if key == 'print':
                    expect(body).to_contain_text('4.2')
                    expect(body).not_to_contain_text('第2章')
                elif key == 'environment':
                    expect(body.locator('.explain-text [data-term="execution"]')).to_have_count(0)
                    expect(body.locator('.related [data-term="execution"]')).to_have_count(1)
                else:
                    expect(body).not_to_contain_text('第5章の概念・記法')
                page.locator('#dict-close').click()
        section = page.locator('[data-example-id="run-predict"]')
        code = section.locator('pre code')
        assert code.text_content() == prediction
        # Two physical rows only, including at the smallest tested width.
        assert code.evaluate("""node => {
            const range = document.createRange();
            range.selectNodeContents(node);
            return new Set([...range.getClientRects()].filter(r => r.width).map(r => r.top)).size === 2;
        }""")
        solution = section.locator('details .edu-terminal pre')
        expect(solution).to_be_hidden()
        assert '14\n7' not in page.locator('#lesson-prose').inner_text()
        toggle = section.locator('summary')
        toggle.click()
        expect(solution).to_be_visible()
        assert solution.text_content() == '14\n7'
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 2')
        toggle.click()
        expect(solution).to_be_hidden()
        for i, item in enumerate(lesson['examples']):
            page.locator('#live-example').select_option(str(i))
            expect(page.locator('#live-code')).to_have_value(item['code'])
        assert not errors, errors
        print(revision, width, 'prediction, line breaks and example selection OK', flush=True)
        page.close()
    browser.close()
