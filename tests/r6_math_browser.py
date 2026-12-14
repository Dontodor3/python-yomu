"""Check retained math pages in the R6 preview. Report absent lesson cards separately."""
import json
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / 'src' / path).read_text(encoding='utf-8'))


def main():
    lessons = [read(f'lessons/{key}.json') for key in read('catalog.json')['lessons']]
    math = [lesson for lesson in lessons if lesson['track'] == 'math']
    assert len(math) == 17
    terms = read('redesign-r3/terms.json')
    missing, cards, answers = [], 0, 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.getenv('R3_BROWSER_CHANNEL'))
        for width in (360, 393, 768, 1280):
            page = browser.new_page(viewport={'width': width, 'height': 900})
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.goto((ROOT / 'r3-build/index.html').as_uri())
            page.locator('[data-track="math"]').click()
            for lesson in math:
                ident = lesson['id']
                page.evaluate("id => location.hash = '#lesson/' + id", ident)
                expect(page.locator('#lesson h1')).to_have_text(lesson['title'])
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'), (width, ident)
                if width != 393:
                    continue
                glossary = page.locator('#lesson-glossary button[data-term]')
                assert glossary.evaluate_all('(bs)=>bs.map(b=>b.dataset.term)') == lesson['terms'], ident
                before = page.evaluate('({...localStorage})')
                if lesson['terms']:
                    page.locator('details.lesson-glossary summary').click()
                for i, key in enumerate(lesson['terms']):
                    glossary.nth(i).click()
                    card = lesson.get('term_context', {}).get(key)
                    if card:
                        expect(page.locator('#dict-body .definition')).to_have_text(card['definition'])
                        page.locator('#dict-body [data-dict-face="full"]').first.click()
                    else:
                        missing.append((ident, key))
                    term = terms.get(key) or read(f'terms/{key}.json')
                    expect(page.locator('#dict-body .definition')).to_have_text(term['definition'])
                    page.locator('#dict-close').click()
                    cards += 1
                assert page.evaluate('({...localStorage})') == before, ident
                opts = page.locator('main .exercise').first.locator('.answer-option')
                assert opts.count() == len(lesson['options']) == len(lesson['feedback'])
                for i, reason in enumerate(lesson['feedback']):
                    opts.nth(i).click()
                    prefix = '正解。' if i == lesson['correct'] else 'もう一度確認：'
                    assert page.locator('#feedback').text_content() == prefix + reason.removeprefix('正解。'), (ident, i)
                    answers += 1
            assert not errors, errors
            page.close()
            print(width, len(math), 'math pages', flush=True)
        browser.close()
    print(f'{answers} primary choices, {cards} global cards, {len(missing)} missing contextual cards')


if __name__ == '__main__':
    main()
