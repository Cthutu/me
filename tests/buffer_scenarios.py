"""Buffer submenu, close confirmation and reusable special reports."""
from language_scenarios import await_text


def run(binary, folder, Session):
    source = folder / 'keep.txt'
    source.write_bytes(b'original')
    with Session(binary, folder, str(source)) as session:
        session.send(' bi')
        await_text(session, b'Buffer information')
        session.send(b'\x1b')
        session.send(' bd')
        await_text(session, b'Buffer diagnostics')
        session.send(b'\x1b')
        session.send('iunsaved ')
        session.send(b'\x1b')
        session.send(' bk')
        await_text(session, b'Discard unsaved changes')
        session.send('n')
        session.send(' bs')
        session.drain(.5)
        assert source.read_bytes() == b'unsaved original'
        session.send('iignored ')
        session.send(b'\x1b')
        session.send(b'\x17')
        session.send('y')
        session.command('doctor')
        await_text(session, b'ME tooling report', timeout=70)
        session.command('doctor')
        session.drain(3)
        session.quit()
    snapshot = next((folder / 'home').rglob('snapshot'))
    assert snapshot.read_bytes().count(b'ME tooling report') == 1
    with Session(binary, folder) as session:
        await_text(session, b'*doctor*')
        session.send(' bk')
        session.quit()
    assert b'ME tooling report' not in snapshot.read_bytes()
    assert source.read_bytes() == b'unsaved original'
    print('PASS buffer submenu, discard confirmation and Doctor reuse', flush=True)
