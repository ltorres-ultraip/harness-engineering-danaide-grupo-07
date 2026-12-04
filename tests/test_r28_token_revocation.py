"""T04: revocación efectiva al retirar el token y recargar todas las instancias."""

from datetime import timedelta

from t04_support import (
    ISSUED_AT, ROLES, ControlledClock, assert_identity, assert_unauthorized,
    bearer, configure, identity_record, load_auth,
)


def test_r28_r01_removed_token_is_rejected_after_all_instances_restart(monkeypatch):
    revoked = identity_record()
    retained = identity_record("operaciones-demo-01", ROLES[1])
    configure(monkeypatch, [revoked, retained])
    clock = ControlledClock(ISSUED_AT + timedelta(hours=1))
    running = [load_auth(clock), load_auth(clock)]
    for instance in running:
        assert_identity(instance.authenticate(bearer(revoked)), revoked)

    configure(monkeypatch, [retained])
    # Editar el entorno no recarga las instantáneas de instancias en ejecución.
    for instance in running:
        assert_identity(instance.authenticate(bearer(revoked)), revoked)

    restarted = [load_auth(clock), load_auth(clock)]
    for instance in restarted:
        assert_unauthorized(instance, bearer(revoked))
        assert_identity(instance.authenticate(bearer(retained)), retained)
