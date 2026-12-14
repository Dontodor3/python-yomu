"""Exercise the built candidate with the real Pyodide worker and authored expectations."""
import json
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def verify(page, lesson):
    ident = lesson['id']
    page.evaluate("id => location.hash = '#lesson/' + id", ident)
    expect(page.locator('#lesson h1')).to_have_text(lesson['title'])
    examples = [x for x in lesson['examples'] if not x.get('external_only')]
    expect(page.locator('#live-example option')).to_have_count(len(examples))
    for index, example in enumerate(examples):
        page.locator('#live-example').select_option(str(index))
        expect(page.locator('#live-code')).to_have_value(example['code'])
        page.locator('#live-run').click()
        expect(page.locator('#live-status')).to_contain_text('Python 3.12', timeout=100000)
        stdout = page.locator('#live-output').text_content()
        error = page.locator('#live-error').text_content()
        assert stdout == (example['stdout'] or '（出力なし）'), (ident, index, stdout)
        if example.get('error'):
            assert error.splitlines()[0].split('（')[0] == example['error'], (ident, index, error)
        else:
            assert error == '（なし）', (ident, index, error)
    print(ident, len(examples), 'verified', flush=True)
    return len(examples)


def main():
    root = Path(__file__).resolve().parents[1]
    chapters = (root / 'src/redesign-r3').glob('chapter*.json')
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=os.getenv('R3_BROWSER_CHANNEL'))
        page = browser.new_page()
        page.goto((root / 'r3-build/index.html').as_uri())
        page.locator('[data-track="python"]').click()
        count = sum(verify(page, lesson)
                    for chapter in sorted(chapters, key=lambda p: int(p.stem[7:]))
                    for lesson in json.loads(chapter.read_text(encoding='utf-8')))
        assert count > 0
        print(f'Pyodide: {count} candidate examples verified')
        browser.close()


if __name__ == '__main__':
    main()
