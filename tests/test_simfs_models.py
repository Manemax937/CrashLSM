from crashlsm.vfs.simfs import SimFS

def test_r1_operations_are_visible_immediately() -> None:
    fs = SimFS()
    f = fs.create("f")
    fs.append(f, b"abc")
    assert fs.listdir() == ["f"]
    assert fs.pread(f, 0, 10) == b"abc"

    