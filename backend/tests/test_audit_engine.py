import pytest
from app.services.audit_engine import AuditEngine
from app.models import AuditProfile

@pytest.mark.asyncio
async def test_create_audit_run(test_db):
    async with test_db() as session:
        engine = AuditEngine(session)
        run = await engine.create_audit_run(
            owner_id=1,
            target_path="/tmp/test",
            target_type="local",
            profile=AuditProfile.QUICK,
            config={},
        )
        assert run.run_id.startswith("audit-")
        assert run.target_path == "/tmp/test"
        assert run.target_type == "local"
        assert run.profile == AuditProfile.QUICK


@pytest.mark.asyncio
async def test_create_audit_run_invalid_target_type(test_db):
    """Test that create_audit_run rejects invalid target_type."""
    async with test_db() as session:
        engine = AuditEngine(session)
        with pytest.raises(ValueError, match="Invalid target_type"):
            await engine.create_audit_run(
                owner_id=1,
                target_path="/tmp/test",
                target_type="invalid_type",
                profile=AuditProfile.QUICK,
                config={},
            )


@pytest.mark.asyncio
async def test_create_audit_run_invalid_target_path(test_db):
    """Test that create_audit_run rejects empty/whitespace target_path."""
    async with test_db() as session:
        engine = AuditEngine(session)
        with pytest.raises(ValueError, match="target_path must be a non-empty string"):
            await engine.create_audit_run(
                owner_id=1,
                target_path="",
                target_type="local",
                profile=AuditProfile.QUICK,
                config={},
            )


@pytest.mark.asyncio
async def test_create_audit_run_absolute_path_for_local(test_db):
    """Test that create_audit_run requires absolute path for local targets."""
    async with test_db() as session:
        engine = AuditEngine(session)
        # Absolute path should work
        run = await engine.create_audit_run(
            owner_id=1,
            target_path="/tmp/test",
            target_type="local",
            profile=AuditProfile.QUICK,
            config={},
        )
        assert run.target_path == "/tmp/test"
        assert run.target_type == "local"

        # Relative path should fail
        with pytest.raises(ValueError, match="target_path must be an absolute path"):
            await engine.create_audit_run(
                owner_id=1,
                target_path="relative/path",
                target_type="local",
                profile=AuditProfile.QUICK,
                config={},
            )

        # Non-local target types should not require absolute path
        run = await engine.create_audit_run(
            owner_id=1,
            target_path="relative/path",
            target_type="git",
            profile=AuditProfile.QUICK,
            config={},
        )
        assert run.target_type == "git"
