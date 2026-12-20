"""Shared real-terminal selection checks for Linux PTY and Windows ConPTY."""
import time
import struct


def envelope(payload):
    checksum = 14695981039346656037
    for byte in payload:
        checksum = ((checksum ^ byte) * 1099511628211) & ((1 << 64) - 1)
    return payload + struct.pack('<Q', checksum)


def continuation_versions(binary, folder, session_type):
    path = folder / 'legacy-selection.txt'
    path.write_bytes(b'one two three')
    with session_type(binary, folder, path.name) as session:
        session.send('w')
        session.send('q')
        session.wait()
    snapshot = next((folder / 'home').rglob('snapshot'))
    data = snapshot.read_bytes()
    offset = 0

    def number():
        nonlocal offset
        value, = struct.unpack_from('<Q', data, offset)
        offset += 8
        return value

    def text():
        nonlocal offset
        count = number()
        value = data[offset:offset + count]
        offset += count
        return value

    assert text() == b'ME/MS1/7'
    text()  # startup folder
    assert number() == 1
    text(); text()  # path and saved baseline
    number(); number()  # file flags
    report_flag = offset
    assert number() == 0  # v6 special-report flag
    # v7 mode override (0 = automatic). Versions 1-5 predate both fields, so
    # the legacy payloads below drop these 16 bytes together.
    assert number() == 0
    text()  # document
    assert number() == 0 and number() == 0  # no history/caret hints to migrate
    view_start = offset
    assert number() == 1
    legacy = bytearray(struct.pack('<Q', 1))
    legacy.extend(struct.pack('<8Q', *(number() for _ in range(8))))
    unit_offset = offset
    assert number() == 2
    legacy.extend(struct.pack('<Q', number()))  # active view
    access_start = offset
    count = number()
    for _ in range(count):
        number()
    pane_start = offset
    for version in (1, 2, 3, 4, 5):
        header = struct.pack('<Q', 8) + f'ME/MS1/{version}'.encode()
        payload = header + data[16:report_flag] + data[report_flag + 16:view_start] + (data[view_start:access_start] if version == 5 else legacy)
        if version >= 3:
            payload += data[access_start:pane_start]
        if version >= 4:
            payload += data[pane_start:-8]
        snapshot.write_bytes(envelope(payload))
        path.write_bytes(b'one two three')
        with session_type(binary, folder) as session:
            # Legacy ranges have no word unit; infer character selection.
            session.send('liX')
            saved(session, path, b'X three' if version == 5 else b'Xtwo three')
            session.quit()
        assert snapshot.read_bytes()[8:16] == b'ME/MS1/7'

    damaged = bytearray(data[:-8])
    struct.pack_into('<Q', damaged, unit_offset, 99)
    snapshot.write_bytes(envelope(damaged))
    with session_type(binary, folder) as session:
        assert b'Invalid continuation selection unit' in session.output
        session.quit()


def saved(session, path, expected):
    session.send(b'\x13')
    deadline = time.monotonic() + 8
    while path.read_bytes() != expected and time.monotonic() < deadline:
        session.drain(.1)
    assert path.read_bytes() == expected, (path.read_bytes(), expected)


def run(binary, folder, session_type):
    cases = [
        ('repeated-word', 'one two three four', b'wwwiX', b'X four'),
        ('counted-repeat', 'one two three four', b'w2wiX', b'X four'),
        ('repeat-alias', 'one two three four', b'wWWiX', b'X four'),
        ('repeated-line', 'one\ntwo\nthree\nfour', b'vvviX', b'Xfour'),
        ('counted-line-repeat', 'one\ntwo\nthree\nfour', b'v2viX', b'Xfour'),
        ('repeat-fine-tune', 'one two three', b'wwHwiX', b'X three'),
        ('word', 'one two three', b'wlHliX', b'X three'),
        ('character', 'é👩‍💻 tail', b'LliX', b'Xtail'),
        ('shift-arrow', 'é👩‍💻 tail', b'\x1b[1;2CliX', b'Xtail'),
        ('line-trim', 'one\nTWO\nlast', b'vjHiX', b'X\nlast'),
        ('line-restore', 'one\nTWO\nlast', b'vjHliX', b'Xlast'),
        ('switch-unit', 'one two three', b'wvHiX', b'Xe two three'),
        ('vertical-word', 'one two\nabc def\n', b'wjiX', b'X def\n'),
    ]
    for name, original, keys, expected in cases:
        path = folder / (name + '.txt')
        path.write_text(original, encoding='utf-8', newline='')
        with session_type(binary, folder, path.name) as session:
            session.send(keys)
            saved(session, path, expected)
            session.quit()

    path = folder / 'escape.txt'
    path.write_text('one two three', encoding='utf-8')
    with session_type(binary, folder, path.name) as session:
        session.send('wl')
        # Escape leaves the caret on the final selected grapheme (T93).
        session.send(b'\x1b')
        session.send('hiX')
        saved(session, path, b'one tXwo three')
        session.quit()

    path = folder / 'continued-word.txt'
    path.write_text('one two three', encoding='utf-8')
    with session_type(binary, folder, path.name) as session:
        session.send('w')
        # Normal q preserves the selection; the :q helper deliberately uses Escape.
        session.send('q')
        session.wait()
    with session_type(binary, folder) as session:
        session.send('liX')
        saved(session, path, b'X three')
        session.quit()

    path = folder / 'recorded-selection.txt'
    original = b'one two three\none two three'
    path.write_bytes(original)
    with session_type(binary, folder, path.name) as session:
        session.send('[wwHwiX')
        session.send(b'\x1b')
        session.send(']j')
        session.send(b'\x1b[H')
        session.send('.')
        saved(session, path, b'X three\nX three')
        session.send(b'\x1a')
        saved(session, path, b'X three\none two three')
        session.quit()
    continuation_versions(binary, folder, session_type)

