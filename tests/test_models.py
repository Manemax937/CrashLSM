from crashlsm.vfs.models import ADVERSARIAL, POSIX_WEAK, Filler


def test_posix_weak_model_name() -> None:
    assert POSIX_WEAK.name == "posix-weak"


def test_adversarial_model_uses_garbage_filler() -> None:
    assert ADVERSARIAL.ordered_namespace is False
    assert ADVERSARIAL.filler is Filler.GARBAGE
