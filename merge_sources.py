#!/usr/bin/env python3
"""Refresh the combined SideStore apps.json from both fork sidestore branches.

Entries are included only when at least one version has a real downloadURL, so
SideStore never shows an app entry without a downloadable IPA.  Display names are
plain iBuilder / Madeira; fork details and the upstream base version are kept in
localizedDescription.  Run from the root of this repository (writes ./apps.json).
"""
import json
import pathlib
import re
import sys
import time
import urllib.request


def fetch(url):
    req = urllib.request.Request(
        f'{url}?t={int(time.time())}',
        headers={'Cache-Control': 'no-cache', 'User-Agent': 'sidestore-source-updater'},
    )
    with urllib.request.urlopen(req, timeout=45) as response:
        return response.read().decode()


def base_version(url, pattern, fallback):
    try:
        m = re.search(pattern, fetch(url))
        if m:
            return m.group(1)
    except Exception as exc:
        print(f'WARNING: could not read upstream base version from {url}: {exc}', file=sys.stderr)
    return fallback


SPECS = {
    'dev.ibuilder.app': {
        'branch_url': 'https://raw.githubusercontent.com/sinesterrr/iBuilder/sidestore/apps.json',
        'version_url': 'https://raw.githubusercontent.com/sinesterrr/iBuilder/main/ios-app/project.yml',
        'version_re': r'MARKETING_VERSION:\s*"?([0-9]+(?:\.[0-9]+)+)"?',
        'version_fallback': '0.2.7',
        'name': 'iBuilder',
        'subtitle': 'Switch games on iPhone',
        'developerName': 'sinesterrr (fork of Absenti)',
        'description': lambda base: (
            'Personal fork of iBuilder by sinesterrr with a per-game Force iPhone '
            'rumble option: routes rumble to the iPhone Taptic Engine even when a '
            'controller advertises haptics it does not have (e.g. GameSir X5 Lite).\n\n'
            f'Based on upstream iBuilder v{base}.\n\n'
            'No game, firmware or key is included or downloaded. Use it only with '
            'your own games and prod.keys of your own console. Not affiliated with '
            'Nintendo or Apple.'
        ),
    },
    'com.willfaust.madeora': {
        'branch_url': 'https://raw.githubusercontent.com/sinesterrr/Madeira/sidestore/apps.json',
        'version_url': 'https://raw.githubusercontent.com/sinesterrr/Madeira/main/app/Madeira.xcodeproj/project.pbxproj',
        'version_re': r'MARKETING_VERSION = "?([0-9]+(?:\.[0-9]+)+)"?;',
        'version_fallback': '0.3.4',
        'name': 'Madeira',
        'subtitle': 'Windows PC games on iPhone',
        'developerName': 'sinesterrr (fork of willfaust)',
        'description': lambda base: (
            'Personal fork of Madeira by sinesterrr with the Force iPhone rumble '
            'option: player 1 game rumble plays on the iPhone Taptic Engine instead of '
            'a controller that reports haptics but has no vibration motors (e.g. '
            'GameSir X5 Lite).\n\n'
            f'Based on upstream Madeira v{base}.\n\n'
            'Madeira runs Windows PC games on an iPhone with no jailbreak, using '
            'FEX-Emu, Wine and DXMT. Requires iOS 26 or later and JIT.\n\n'
            'No game, firmware or key is included or downloaded. Fork of '
            'github.com/willfaust/Madeira.'
        ),
    },
    'com.aoshuang.manicemu': {
        'branch_url': 'https://raw.githubusercontent.com/sinesterrr/ManicEMU/sidestore/apps.json',
        'version_url': 'https://raw.githubusercontent.com/sinesterrr/ManicEMU/main/ManicEmu/ManicEmu/Resources/Config-Base.xcconfig',
        'version_re': r'APP_VERSION\s*=\s*"?([0-9]+(?:\.[0-9]+)+)"?',
        'version_fallback': '2.1.0',
        'name': 'Manic EMU',
        'subtitle': 'All-in-one retro game emulator',
        'developerName': 'sinesterrr (fork of Manic EMU)',
        'description': lambda base: (
            'Personal fork of Manic EMU by sinesterrr with the Force iPhone rumble '
            'option: game rumble plays on the iPhone\'s Taptic Engine instead of a '
            'controller that reports haptics but has no vibration motors (e.g. '
            'GameSir X5 Lite).\n\n'
            f'Based on upstream Manic EMU v{base}.\n\n'
            'No games, BIOS or system files are included or downloaded. Use it only '
            'with legally obtained backups of games you own. Fork of '
            'github.com/Manic-EMU/ManicEMU (AGPL-3.0).'
        ),
    },
}


def main():
    path = pathlib.Path(__file__).resolve().parent / 'apps.json'
    current = json.loads(path.read_text())
    existing = {app['bundleIdentifier']: app for app in current.get('apps', [])}
    merged = []
    for bundle_id, spec in SPECS.items():
        try:
            data = json.loads(fetch(spec['branch_url']))
            source_app = next(
                (app for app in data.get('apps', []) if app.get('bundleIdentifier') == bundle_id),
                None,
            )
            if not source_app:
                raise RuntimeError(f'no app with bundle id {bundle_id}')
        except Exception as exc:
            print(f'WARNING: could not fetch {bundle_id}: {exc}', file=sys.stderr)
            source_app = existing.get(bundle_id)
            if not source_app:
                continue
        versions = [
            v for v in source_app.get('versions', [])
            if v.get('downloadURL') and v.get('version')
        ]
        if not versions:
            print(f'{bundle_id}: no built IPA yet; hiding entry (no download URL)')
            continue
        base = base_version(spec['version_url'], spec['version_re'], spec['version_fallback'])
        source_app['name'] = spec['name']
        source_app['subtitle'] = spec['subtitle']
        source_app['developerName'] = spec['developerName']
        source_app['localizedDescription'] = spec['description'](base)
        source_app['versions'] = versions
        merged.append(source_app)
        print(f'{bundle_id}: {spec["name"]} {versions[0].get("version")} (upstream v{base})')
    current['apps'] = merged
    path.write_text(json.dumps(current, indent=2, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
