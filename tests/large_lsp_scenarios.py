"""Real-provider large-document navigation, restart and unsaved edit checks."""
import os
import re
from pathlib import Path
import shutil
import time


def run(binary, folder, Session, screen):
    nerd = shutil.which('nerd')
    if nerd is None:
        print('SKIP large LSP documents: Nerd is unavailable', flush=True)
        return False
    mods = Path(os.environ.get('NERD_LIB_PATH', str(Path(nerd).resolve().parent / 'mods')))
    api = mods / 'std/vulkan/api.n'
    if not api.exists():
        print('SKIP large LSP documents: Vulkan bindings are unavailable', flush=True)
        return False
    original_api = api.read_bytes()
    lines = original_api.decode().splitlines()
    alias_line = next(i for i, line in enumerate(lines) if 'pub VkInstance :: ^VkInstance_T' in line)
    alias_column = lines[alias_line].index('^VkInstance_T')
    opaque_line = next(i for i, line in enumerate(lines) if 'pub VkInstance_T :: plex #c' in line)
    original = os.environ.get('ME_LARGE_LSP_MAIN')
    main = Path(original).resolve() if original else folder / 'main.n'
    if not original:
        main.write_text('use std.vulkan\nmain :: fn () {\n    instance : VkInstance\n    _ := instance\n}\n')
    original_main = main.read_bytes()
    main_lines = original_main.decode().splitlines()
    target_line = next(i for i, line in enumerate(main_lines) if 'VkInstance' in line)
    target_column = main_lines[target_line].index('VkInstance')

    def wait(session, predicate, label, timeout=90):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            shown = screen(session)
            if b'LSP!' in shown:
                log = folder / 'home/.config/me/lsp.log'
                raise AssertionError((label, shown, log.read_text() if log.exists() else 'no LSP log'))
            if predicate(shown):
                return shown
            session.drain(.1)
        raise AssertionError((label, screen(session)))

    def ready(session):
        def settled(shown):
            statuses = [row for row in shown.splitlines() if b'Nerd' in row and b'LSP' in row]
            return any(b'LSP~' not in row and b'LSP\xe2\x80\xa6' not in row and b'LSP!' not in row for row in statuses)
        return wait(session, settled, 'language synchronisation')

    with Session(binary, folder, '-r', str(main)) as session:
        ready(session)
        session.send(f'{target_line}j' if target_line else '')
        session.send(f'{target_column}l' if target_column else '')
        session.send('gd')
        wait(session, lambda s: f'{alias_line + 1}:'.encode() in s and b'2/2' in s, 'VkInstance alias')
        ready(session)
        session.send(b'\x1b[H')
        session.send(f'{alias_column}l')
        session.send('gd')
        wait(session, lambda s: f'{opaque_line + 1}:'.encode() in s, 'opaque declaration')
        ready(session)
        session.command('lsp-restart')
        ready(session)
        session.send('4lZ')
        wait(session, lambda s: b'Hover' in s, 'hover after restart')
        session.send(b'\x1b', .2)
        # Both documents remain open; select the original buffer explicitly.
        session.command('buffer 1')
        session.command(str(target_line + 1))
        session.send(b'\x1b[H')
        session.send(f'{target_column}l' if target_column else '')
        wait(session, lambda s: b'1/2' in s, 'main buffer after restart')
        ready(session)
        session.send('2li')
        session.send(b'\x1b[32;5u')
        wait(session, lambda s: b'Completion' in s, 'Vulkan completion after restart')
        session.send(b'\x1b', .2)
        session.send(b'\x1b', .2)
        session.command('buffer 2')
        session.command(str(alias_line + 1))
        session.send(b'\x1b[H')
        session.send(f'{alias_column}l')
        wait(session, lambda s: b'2/2' in s, 'large buffer after restart')
        ready(session)
        # An unsaved whitespace edit exercises a multi-megabyte didChange.
        session.send('i ')
        ready(session)
        session.send(b'\x1b', .2)
        session.send('gd')
        wait(session, lambda s: f'{opaque_line + 1}:'.encode() in s, 'definition after large didChange')
        ready(session)
        session.send(b'\x1a')
        ready(session)
        session.command(str(alias_line + 1))
        session.send(b'\x1b[H')
        session.send(f'{alias_column}l')
        # Publish and clear a real error from the generated document as well.
        session.send('i__ME_T108_missing_type__ ')
        wait(session, lambda s: re.search(rb'E:[1-9][0-9]*', s), 'large-document diagnostic')
        session.send(b'\x1b', .2)
        # Ordinary typed characters are individually undoable.
        session.send(b'\x1a' * len('__ME_T108_missing_type__ '))
        ready(session)
        wait(session, lambda s: b'E:0 W:0' in s, 'diagnostic cleared after undo')
        session.command(str(alias_line + 1))
        session.send(b'\x1b[H')
        session.send(f'{alias_column + 1}lZ')
        wait(session, lambda s: b'Hover' in s, 'hover after undo/resynchronisation')
        session.normal()
        session.quit('q!')
    assert api.read_bytes() == original_api, 'test changed the installed bindings'
    assert main.read_bytes() == original_main, 'test changed the main source'
    print(f'PASS large LSP documents: {len(original_api)} source bytes, definition chain, restart, diagnostics, hover, completion and unsaved edit/undo', flush=True)
