"""Real-input regression checks for q/v/y/x/p and n/N."""
from selection_scenarios import saved


def run(binary, folder, session_type):
    for name, source, keys, expected in [
        ('line-v', b'one\ntwo\nthree', b'vviX', b'Xthree'),
        ('line-count', b'one\ntwo\nthree', b'2viX', b'Xthree'),
        ('copy-paste', b'one two', [b'wy', b'\x1b', b'\x1b[Fp'], b'one twoone'),
        ('cut-paste', b'one two', [b'wx', b'p'], b'one two'),
        ('search-N', b'one two one three one', b'/one\rnnNiX', b'one two X three one'),
        ('insert-literals', b'', b'iqvpxyN\x11!', b'qvpxyN!'),
    ]:
        path = folder / (name + '.txt')
        path.write_bytes(source)
        with session_type(binary, folder, path.name) as session:
            for chunk in keys if isinstance(keys, list) else [keys]:
                session.send(chunk)
            try:
                saved(session, path, expected)
            except AssertionError as error:
                raise AssertionError((name, bytes(session.output[-3000:]))) from error
            session.quit()

    path = folder / 'safe-q.txt'
    path.write_bytes(b'old')
    with session_type(binary, folder, path.name) as session:
        session.send(b'iNEW\x11!')
        session.send(b'\x1b')
        # Both enhanced Ctrl+Q reports and the legacy control byte are unbound.
        session.send(b'\x11\x1b[113;5;113u\x1b[113;5:3u')
        session.send('q')
        session.wait()
    assert path.read_bytes() == b'old', 'Normal q must not save the backing file'
    with session_type(binary, folder) as session:
        session.send('iX')
        saved(session, path, b'NEW!Xold')
        session.quit()

    path = folder / 'prompt-q.txt'
    path.write_bytes(b'kept')
    with session_type(binary, folder, path.name) as session:
        session.send(':e qvpxyN')
        session.send(b'\x11')
        session.send(b'\x1b')
        session.send('iX')
        saved(session, path, b'Xkept')
        session.quit()
