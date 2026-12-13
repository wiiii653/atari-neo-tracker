"""Exercise real Space key events in the packaged offline editor with Playwright."""

from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from playwright.sync_api import sync_playwright

KIT = Path(__file__).resolve().parents[2] / 'build/tracker-v041-beta.6.zip'


def main():
    with TemporaryDirectory() as folder, ZipFile(KIT) as kit, sync_playwright() as pw:
        editor = Path(kit.extract('export.html', folder))
        browser = pw.chromium.launch()
        page = browser.new_page()
        page.goto(editor.as_uri())
        play, loop = page.locator('#play'), page.locator('#loop')
        press = page.keyboard.press
        loop.focus()
        press('Space')
        assert loop.get_attribute('aria-pressed') == 'true'
        assert 'Play loop' in play.inner_text()
        press('Tab')
        press('Space')
        assert 'Stop' in play.inner_text()
        press('Space')
        assert 'Play loop' in play.inner_text()
        title = page.locator('#title')
        title.focus()
        press('End')
        before = title.input_value()
        press('Space')
        assert title.input_value() == before + ' '
        page.reload()
        cell = page.locator('[aria-label="L2 row 01"]')
        cell.focus()
        press('Space')
        assert 'cursor' in cell.get_attribute('class')
        assert 'Play song' in play.inner_text()
        press('Escape')
        press('Space')
        assert 'Stop' in play.inner_text()
        press('Space')
        cell.click()
        press('Space')
        assert 'Stop' in play.inner_text()
        browser.close()
        print('Space passed on toolbar, Play, title, keyboard and pointer grid input')


if __name__ == '__main__':
    main()
