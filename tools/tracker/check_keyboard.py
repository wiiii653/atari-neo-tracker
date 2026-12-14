"""Exercise transport and high-note entry in the packaged offline editor with Playwright."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from playwright.sync_api import sync_playwright

from build_kit import KIT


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
        page.click('#play')  # stop playback
        page.click('#new')
        page.select_option('#octave', '6')
        press('m')
        press(',')
        page.locator('#piano button').last.click()
        with page.expect_download() as download:
            page.click('#save')
        project = Path(folder) / 'high.v035.json'
        download.value.save_as(project)
        notes = json.loads(project.read_text())['patterns'][0]
        assert [row[0][0] for row in notes[:3]] == [95, 96, 96]
        page.click('#new')
        page.set_input_files('#file', project)
        page.wait_for_function("document.querySelector('#status').textContent.startsWith('Ready')")
        for row in ('01', '02'):
            assert 'C-7' in page.locator(f'[aria-label="L1 row {row}"]').inner_text()
        with page.expect_download() as export:
            page.click('#export')
        assert export.value.suggested_filename.endswith('.xex')
        print('B6 and both C7 input methods passed save, reopen and XEX export')
        browser.close()
        print('Space passed on toolbar, Play, title, keyboard and pointer grid input')


if __name__ == '__main__':
    main()
