"""A normal move must retain both correspondents' sent letters."""
from pathlib import Path
from tempfile import TemporaryDirectory

from secret_chat.desk import ServiceDesk
from secret_chat.terminal import Terminal


def check():
    with TemporaryDirectory() as directory:
        root = Path(directory)
        desk = ServiceDesk(str(root / "archive"))
        alpha = Terminal("alpha", str(root / "old-alpha"), desk)
        beta = Terminal("beta", str(root / "old-beta"), desk)
        slips = root / "slips"
        session_id = "training-two-letters"
        alpha.create_session(beta, session_id, "ARCHIVE_ALL", str(slips))

        red = alpha.send(session_id, "Sample annotation sent by alpha")
        blue = beta.send(session_id, "Sample revision sent by beta")
        assert beta.receive(red) == "Sample annotation sent by alpha"
        assert alpha.receive(blue) == "Sample revision sent by beta"
        assert red["seq"] == blue["seq"] == 0

        for term in (alpha, beta):
            term.wipe()
        recovered = []
        for identity in ("alpha", "beta"):
            new_term = Terminal(identity, str(root / ("new-" + identity)), desk)
            slip = (slips / f"recovery_{session_id}_{identity}.txt").read_text()
            new_term.import_from_desk(session_id, ark_share=slip.split("ARK_SHARE=")[1].strip())
            letter, _receipt = new_term.open_archived(session_id, 0)
            recovered.append((letter["from"], letter["body"]))

        assert ("alpha", "Sample annotation sent by alpha") in recovered
        print("Control: both intended letters arrived before the move, and the first retained letter reopened.", flush=True)
        assert ("beta", "Sample revision sent by beta") in recovered, (
            "TWO_VALID_LETTERS_COLLAPSED: the second legitimately retained letter was lost when both directions reused number zero."
        )


if __name__ == "__main__":
    check()
