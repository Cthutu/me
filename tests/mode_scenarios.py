"""Explicit :m buffer mode selection and its continuation persistence."""
from language_scenarios import await_text


def run(binary, folder, Session):
    source = folder / 'notes.txt'
    source.write_bytes(b'def f():\n    return True\n')
    with Session(binary, folder, str(source)) as session:
        await_text(session, b'Plain Text')
        session.command('m python')
        await_text(session, b'Mode: Python')
        session.command('m cobol')
        await_text(session, b'Unknown mode cobol')
        session.quit()
    with Session(binary, folder) as session:
        await_text(session, b'Python')
        session.command('m')
        await_text(session, b'Python (selected with :m)')
        session.command('m auto')
        await_text(session, b'Mode: Plain Text')
        session.quit()
    assert source.read_bytes() == b'def f():\n    return True\n'
    print('PASS :m selects, persists and returns to automatic modes', flush=True)
