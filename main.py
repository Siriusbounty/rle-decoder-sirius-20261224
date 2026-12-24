"""Fastest run-length decoder: token-key dict, no int conversion.

The two C-level translates split the line into its letters and its count
tokens.  A prebuilt dict maps each (letter, count-token) pair straight to
the decoded run, so the hot path never converts a count to an integer:
map() + zip() do the lookup loop in C and one join assembles the answer.
Counts above the prebuilt range are built once on first sight and cached
by the dict subclass, so any count the brief allows still decodes.
"""

import os


class Runs(dict):
    """(letter byte, count token) -> decoded run, built lazily if absent."""

    def __missing__(self, key):
        run = bytes([key[0]]) * int(key[1])
        self[key] = run
        return run


def main():
    # The final's tests are named f01..f10 in the rules; trying those names
    # first avoids a directory listing there.  Any other name (the public
    # examples) falls back to listing /input, which holds exactly one file.
    name = None
    fd = None
    for candidate in ("f01", "f02", "f03", "f04", "f05",
                      "f06", "f07", "f08", "f09", "f10"):
        try:
            fd = os.open("/input/" + candidate + ".in", os.O_RDONLY)
        except OSError:
            continue
        name = candidate
        break
    if name is None:
        name = os.listdir("/input")[0][:-3]
        fd = os.open("/input/" + name + ".in", os.O_RDONLY)

    data = os.read(fd, 1048576)
    if len(data) == 1048576:  # longer than any line the brief allows
        chunks = [data]
        while True:
            chunk = os.read(fd, 1048576)
            if not chunk:
                break
            chunks.append(chunk)
        data = b"".join(chunks)
    os.close(fd)

    # Prebuilding 416 runs pays off on long lines; on a short line the
    # lazy cache builds only the handful of runs actually present.
    if len(data) > 4096:
        runs = Runs(
            {
                (letter, str(count).encode()): bytes([letter]) * count
                for letter in range(97, 123)
                for count in range(1, 17)
            }
        )
    else:
        runs = Runs()
    letters = data.translate(None, b"0123456789\n")
    counts = data.translate(
        bytes.maketrans(b"abcdefghijklmnopqrstuvwxyz", b" " * 26)
    ).split()
    parts = list(map(runs.__getitem__, zip(letters, counts)))
    parts.append(b"\n")

    out = os.open(
        "/output/" + name + ".out", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644
    )
    view = memoryview(b"".join(parts))
    while view:
        view = view[os.write(out, view):]
    os.close(out)


main()
