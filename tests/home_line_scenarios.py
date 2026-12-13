"""Shared real-input checks for staged Home and moving line selections."""
from selection_scenarios import saved

HOME = b'\x1b[H'
END = b'\x1b[F'
BACK = b'\x1b[1;3D'
FORWARD = b'\x1b[1;3C'
UP = b'\x1b[1;3A'
DOWN = b'\x1b[1;3B'


def run(binary, folder, session_type):
    original = b'top\n  middle\nlast'
    for name, keys, expected in [
        ('zero-first', b'0', b'top\n  Xmiddle\nlast'),
        ('zero-second', b'00', b'top\nX  middle\nlast'),
        ('zero-third', b'000', b'Xtop\n  middle\nlast'),
        ('home-first', HOME, b'top\n  Xmiddle\nlast'),
        ('home-second', HOME * 2, b'top\nX  middle\nlast'),
        ('home-third', HOME * 3, b'Xtop\n  middle\nlast'),
        ('mixed-home', b'0' + HOME + b'0', b'Xtop\n  middle\nlast'),
        ('home-back', b'000' + BACK, b'top\nX  middle\nlast'),
        ('home-alt-h', b'000\x1bh\x1bh', b'top\n  Xmiddle\nlast'),
        ('home-forward', b'000' + BACK + FORWARD, b'Xtop\n  middle\nlast'),
        ('home-alt-l', b'000\x1bh\x1bl', b'Xtop\n  middle\nlast'),
    ]:
        path = folder / (name + '.txt')
        path.write_bytes(original)
        with session_type(binary, folder, path.name) as session:
            session.send(b'j' + END + keys + b'iX')
            saved(session, path, expected)
            session.quit()

    path = folder / 'count-zero.txt'
    rows = [str(i) for i in range(12)]
    path.write_text('\n'.join(rows), encoding='utf-8', newline='')
    with session_type(binary, folder, path.name) as session:
        session.send('10j0iX')
        rows[10] = 'X10'
        saved(session, path, '\n'.join(rows).encode())
        session.quit()

    for name, source, keys, expected in [
        ('block-up', b'head\none\ntwo\ntail', b'jvv' + UP, b'one\ntwo\nhead\ntail'),
        ('block-down', b'head\none\ntwo\ntail', b'jvv' + DOWN, b'head\ntail\none\ntwo'),
        ('counted-down', b'head\none\ntwo\ntail', b'v2' + DOWN, b'one\ntwo\nhead\ntail'),
        ('last-up-crlf', b'head\r\none\r\nlast', b'jjv' + UP, b'head\r\nlast\r\none'),
        ('keep-final-newline', b'head\none\n', b'v' + DOWN, b'one\nhead\n'),
        # Without a line selection the caret's line moves.
        ('caret-down', b'head\none\ntwo\ntail', b'jl' + DOWN, b'head\ntwo\none\ntail'),
        ('caret-up-crlf', b'head\r\none\r\nlast', b'jj' + UP, b'head\r\nlast\r\none'),
    ]:
        path = folder / (name + '.txt')
        path.write_bytes(source)
        with session_type(binary, folder, path.name) as session:
            session.send(keys)
            saved(session, path, expected)
            session.send(b'\x1a')
            saved(session, path, source)
            session.send(b'\x12')
            saved(session, path, expected)
            session.quit()

    path = folder / 'moved-selection.txt'
    path.write_bytes(b'head\none\ntwo\ntail')
    with session_type(binary, folder, path.name) as session:
        session.send(b'jvv' + UP + UP + b'iX')
        saved(session, path, b'Xhead\ntail')
        session.quit()

    # Insert mode moves the caret's line too and keeps typing at the caret.
    path = folder / 'insert-line-move.txt'
    path.write_bytes(b'head\none\ntwo\ntail')
    with session_type(binary, folder, path.name) as session:
        session.send(b'jli' + UP + b'X' + DOWN + DOWN + b'Y')
        saved(session, path, b'head\ntwo\noXYne\ntail')
        session.quit()

    path = folder / 'move-macro.txt'
    path.write_bytes(b'a\nb\nc\nd')
    with session_type(binary, folder, path.name) as session:
        session.send(b'[v' + DOWN + b']')
        saved(session, path, b'b\na\nc\nd')
        session.send('q')
        session.wait()
    with session_type(binary, folder) as session:
        session.send('.')
        saved(session, path, b'b\nd\na\nc')
        session.send(b'\x1a')
        saved(session, path, b'b\na\nc\nd')
        session.quit()
