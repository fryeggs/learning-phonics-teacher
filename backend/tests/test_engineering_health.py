from pathlib import Path
import importlib.util
import stat

import pytest

from backend.app.main import app


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_runtime_requirements_include_email_validation_for_emailstr():
    requirements = (PROJECT_ROOT / "backend" / "requirements.txt").read_text().splitlines()

    assert any(line.startswith("email-validator==") for line in requirements)


def test_runtime_requirements_pin_passlib_compatible_bcrypt():
    requirements = (PROJECT_ROOT / "backend" / "requirements.txt").read_text().splitlines()

    assert "passlib[bcrypt]==1.7.4" in requirements
    assert "bcrypt==4.0.1" in requirements


def test_token_expiration_uses_timezone_aware_utc():
    source = (PROJECT_ROOT / "backend" / "app" / "services" / "auth_runtime.py").read_text()

    assert "datetime.utcnow()" not in source
    assert "datetime.now(timezone.utc)" in source


def test_runtime_secret_is_strict_in_production_and_private_in_development(tmp_path):
    config_path = PROJECT_ROOT / "backend" / "app" / "security_config.py"
    assert config_path.exists()
    spec = importlib.util.spec_from_file_location("test_security_config", config_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        module.resolve_secret_key({"ENVIRONMENT": "production"}, tmp_path / "production.secret")

    local_path = tmp_path / "development.secret"
    first = module.resolve_secret_key({"ENVIRONMENT": "development"}, local_path)
    second = module.resolve_secret_key({"ENVIRONMENT": "development"}, local_path)
    assert first == second
    assert len(first) >= 32
    assert stat.S_IMODE(local_path.stat().st_mode) == 0o600

    auth_runtime = (PROJECT_ROOT / "backend" / "app" / "services" / "auth_runtime.py").read_text()
    assert "from ..security_config import SECRET_KEY" in auth_runtime
    assert "SECRET_KEY = \"" not in auth_runtime


def test_account_facade_delegates_focused_account_services():
    user_service = (PROJECT_ROOT / "backend" / "app" / "services" / "user_service.py").read_text()
    auth_runtime = (PROJECT_ROOT / "backend" / "app" / "services" / "auth_runtime.py").read_text()
    repository = (PROJECT_ROOT / "backend" / "app" / "services" / "user_repository.py").read_text()
    recovery = (PROJECT_ROOT / "backend" / "app" / "services" / "password_recovery.py").read_text()
    administration = (
        PROJECT_ROOT / "backend" / "app" / "services" / "user_administration.py"
    ).read_text()

    assert "self.auth_sessions = AuthSessionService(db)" in user_service
    assert "staticmethod(PasswordSecurity.hash_password)" in user_service
    assert "staticmethod(TokenCodec.verify_token)" in user_service
    assert "jwt.encode" not in user_service
    assert "jwt.decode" not in user_service
    assert "CryptContext" not in user_service
    assert "class PasswordSecurity" in auth_runtime
    assert "class TokenCodec" in auth_runtime
    assert "class AuthSessionService" in auth_runtime
    assert "self.users = UserRepository(db)" in user_service
    assert "PasswordRecoveryService(" in user_service
    assert "UserAdministrationService(" in user_service
    assert "PasswordResetRequest(" not in user_service
    assert "for model in USER_OWNED_MODELS" not in user_service
    assert "class UserRepository" in repository
    assert "class PasswordRecoveryService" in recovery
    assert "class UserAdministrationService" in administration
    assert ".stage_password_change(" in user_service
    assert "self.stage_password_change(" in recovery
    assert ".stage_password_change(" in administration
    assert "self.db.rollback()" in administration


def test_admin_routes_delegate_queries_mutations_and_disable_security_policy():
    route = (PROJECT_ROOT / "backend" / "app" / "routes" / "admin.py").read_text()
    facade = (PROJECT_ROOT / "backend" / "app" / "services" / "user_service.py").read_text()
    administration = (
        PROJECT_ROOT / "backend" / "app" / "services" / "user_administration.py"
    ).read_text()

    assert "list_users_by_admin(" in route
    assert "list_password_reset_requests_by_admin(" in route
    assert route.count("update_user_by_admin(") == 2
    assert "db.query(User)" not in route
    assert "user.is_active =" not in route
    assert "user.is_admin =" not in route
    assert "revoke_all_sessions(" not in route
    assert "def list_users_by_admin(" in facade
    assert "def list_password_reset_requests_by_admin(" in facade
    assert "def list_users(" in administration
    assert "def list_password_reset_requests(" in administration
    assert "detail=\"account_disabled\"" in administration


def test_phonics_facade_delegates_foundation_state_and_writes():
    facade = (PROJECT_ROOT / "backend" / "app" / "services" / "phonics_service.py").read_text()
    foundation = (PROJECT_ROOT / "backend" / "app" / "services" / "phonics_foundation.py").read_text()

    assert "PhonicsFoundationService(self.db).get_status(user_id)" in facade
    assert "PhonicsFoundationService(self.db).complete(" in facade
    assert "self.foundation =" not in facade
    assert "PhonicsIntroductionProgress" not in facade
    assert "class PhonicsFoundationService" in foundation
    assert "self.db.commit()" in foundation
    assert "PhonicsProgress" not in foundation
    assert "PhonicsSkillEvidence" not in foundation


def test_phonics_facade_and_startup_reuse_the_focused_curriculum_catalog():
    facade = (PROJECT_ROOT / "backend" / "app" / "services" / "phonics_service.py").read_text()
    catalog = (
        PROJECT_ROOT / "backend" / "app" / "services" / "phonics_curriculum.py"
    ).read_text()
    main = (PROJECT_ROOT / "backend" / "app" / "main.py").read_text()

    assert "PhonicsCurriculumCatalog(self.db).ensure_seed_data(force)" in facade
    assert "PhonicsCurriculumCatalog(self.db).get_curriculum()" in facade
    assert "PhonicsCurriculumCatalog(self.db).search(query)" in facade
    assert "PHONICS_RULES" not in facade
    assert "UNIT_ORDER" not in facade
    assert "SEEDED_DATABASE_BINDS" not in facade
    assert "ACTIVE_PHONICS_SESSIONS" not in facade
    assert "class PhonicsCurriculumCatalog" in catalog
    assert catalog.count("selectinload(PhonicsRule.words)") == 2
    assert "PhonicsCurriculumCatalog(db).ensure_seed_data(force=True)" in main
    assert "PhonicsService(db).ensure_seed_data(force=True)" not in main


def test_schema_readiness_is_owned_by_the_database_layer():
    database = (
        PROJECT_ROOT / "backend" / "app" / "models" / "database.py"
    ).read_text()
    facade = (PROJECT_ROOT / "backend" / "app" / "services" / "phonics_service.py").read_text()
    catalog = (
        PROJECT_ROOT / "backend" / "app" / "services" / "phonics_curriculum.py"
    ).read_text()
    recovery = (
        PROJECT_ROOT / "backend" / "app" / "services" / "phonics_session_recovery.py"
    ).read_text()
    main = (PROJECT_ROOT / "backend" / "app" / "main.py").read_text()

    assert "def ensure_tables(" in database
    assert "ensure_tables(self.db.get_bind())" in recovery
    assert "ensure_tables(bind)" in catalog
    assert "ensure_tables(engine)" in main
    assert "Base.metadata.create_all" not in facade
    assert "Base.metadata.create_all" not in catalog
    assert "Base.metadata.create_all" not in main


def test_phonics_submission_delegates_all_progress_writes_to_one_focused_writer():
    facade = (PROJECT_ROOT / "backend" / "app" / "services" / "phonics_service.py").read_text()
    submission = (
        PROJECT_ROOT
        / "backend"
        / "app"
        / "services"
        / "phonics_answer_submission.py"
    ).read_text()
    reader = (PROJECT_ROOT / "backend" / "app" / "services" / "phonics_progress.py").read_text()
    writer = (PROJECT_ROOT / "backend" / "app" / "services" / "phonics_progress_writer.py").read_text()

    assert "self.progress_writer = PhonicsProgressWriter(db)" in submission
    assert "self.progress_writer.record_attempt(" in submission
    assert "self.progress_writer.update_progress(" not in submission
    assert "self.progress_writer.record_skill_evidence(" not in submission
    assert "self.progress_writer.record_daily_activity(" not in submission
    assert "def _update_progress(" not in facade
    assert "def _record_skill_evidence(" not in facade
    assert "def _record_daily_activity(" not in facade
    assert "PhonicsSkillEvidence" not in facade
    assert "class PhonicsProgressWriter" in writer
    assert "def record_attempt(" in writer
    assert "self.update_progress(" in writer
    assert "self.record_skill_evidence(" in writer
    assert "self.record_daily_activity(" in writer
    assert "from .phonics_progress import parse_word_id_set" in writer
    assert "def parse_word_id_set(" in reader


def test_learning_path_reuses_focused_read_model_projections():
    reader = (
        PROJECT_ROOT / "backend" / "app" / "services" / "phonics_progress.py"
    ).read_text()

    assert "def _active_rules(" in reader
    assert "def _project_rule_evidence(" in reader
    assert "def _project_phase_units(" in reader
    assert "def _project_teacher_plan(" in reader
    assert "self.skill_evidence(user_id)" not in reader


def test_phonics_facade_delegates_lesson_projection_without_eager_builder_allocation():
    facade = (PROJECT_ROOT / "backend" / "app" / "services" / "phonics_service.py").read_text()
    builder = (PROJECT_ROOT / "backend" / "app" / "services" / "phonics_lesson_builder.py").read_text()
    starter = (PROJECT_ROOT / "backend" / "app" / "services" / "phonics_session_starter.py").read_text()
    submission = (
        PROJECT_ROOT / "backend" / "app" / "services" / "phonics_answer_submission.py"
    ).read_text()
    recovery = (
        PROJECT_ROOT / "backend" / "app" / "services" / "phonics_session_recovery.py"
    ).read_text()

    assert "self.lesson_builder = PhonicsLessonBuilder(db, word_analyzer)" in starter
    assert "self.lesson_builder = PhonicsLessonBuilder(db, word_analyzer)" in submission
    assert "self.lesson_builder.build_item(" in starter
    assert "self.lesson_builder.build_story_item(" in starter
    assert "self.lesson_builder.prepare(" in starter
    assert "self.lesson_builder.feedback(" in submission
    assert "self.lesson_builder.story_feedback(" in submission
    assert "PhonicsLessonBuilder.needs_decoding_choice_upgrade(items)" in recovery
    assert ").upgrade_missing_decoding_choices(items)" in recovery
    assert "lesson_builder.build_decoding_choices(" not in facade
    assert "self.lesson_builder =" not in facade
    assert "def _build_story_item(" not in facade
    assert "def _build_decoding_choices(" not in facade
    assert "def _normalize_answer(" not in facade
    assert "def _feedback(" not in facade
    assert "class PhonicsLessonBuilder" in builder
    assert "def needs_decoding_choice_upgrade(" in builder
    assert "def upgrade_missing_decoding_choices(" in builder
    assert ".join(PhonicsRule.words)" in builder
    assert "PhonicsWord.rule_id.in_(pending_rule_ids)" in builder
    assert "self.analyzer.prepare(tokens)" in builder
    assert "self.analyzer.analyze(token)" in builder
    assert "self.analyzer.locate_grapheme_segments(" in builder


def test_phonics_facade_delegates_word_selection_without_eager_selector_allocation():
    facade = (PROJECT_ROOT / "backend" / "app" / "services" / "phonics_service.py").read_text()
    selector = (
        PROJECT_ROOT / "backend" / "app" / "services" / "phonics_word_selector.py"
    ).read_text()
    starter = (
        PROJECT_ROOT / "backend" / "app" / "services" / "phonics_session_starter.py"
    ).read_text()

    assert "PhonicsSessionStarter(" in facade
    assert "self.word_selector = PhonicsWordSelector(" in starter
    assert "self.word_selector.select_diagnostic_words(" in starter
    assert "self.word_selector.select_teacher_words(" in starter
    assert "self.word_selector.select_words(" in starter
    assert "PhonicsWordSelector" not in facade
    assert "self.word_selector =" not in facade
    assert "def _select_diagnostic_words(" not in facade
    assert "def _select_teacher_words(" not in facade
    assert "def _starter_recall_pool(" not in facade
    assert "def _select_words(" not in facade
    assert "class PhonicsWordSelector" in selector
    assert "self.progress_reader.learning_path(user_id)" in selector
    assert "def select_diagnostic_words(" in selector
    assert "def select_teacher_words(" in selector
    assert "def select_words(" in selector
    assert "def ordered_practice_words(" in selector


def test_phonics_facade_delegates_the_complete_session_start_command():
    facade = (PROJECT_ROOT / "backend" / "app" / "services" / "phonics_service.py").read_text()
    starter = (
        PROJECT_ROOT / "backend" / "app" / "services" / "phonics_session_starter.py"
    ).read_text()
    repository = (
        PROJECT_ROOT / "backend" / "app" / "services" / "phonics_session_repository.py"
    ).read_text()

    assert "return PhonicsSessionStarter(" in facade
    assert "uuid.uuid4()" not in facade
    assert "PhonicsStudySession(" not in facade
    assert "class PhonicsSessionStarter" in starter
    assert "self.sessions.stage_replacement(" in starter
    assert "PhonicsStudySession(" not in starter
    assert 'update({"status": "abandoned"}' in repository
    assert "PhonicsStudySession(" in repository
    assert "self.db.commit()" in starter


def test_phonics_facade_delegates_active_session_recovery():
    facade = (PROJECT_ROOT / "backend" / "app" / "services" / "phonics_service.py").read_text()
    recovery = (
        PROJECT_ROOT
        / "backend"
        / "app"
        / "services"
        / "phonics_session_recovery.py"
    ).read_text()
    repository = (
        PROJECT_ROOT / "backend" / "app" / "services" / "phonics_session_repository.py"
    ).read_text()

    assert "PhonicsSessionRecoveryService(" in facade
    assert ").current(user_id)" in facade
    assert ").active_items(session_id)" in facade
    assert "PhonicsStudySession" not in facade
    assert "json.loads(" not in facade
    assert "ensure_tables(" not in facade
    assert "class PhonicsSessionRecoveryService" in recovery
    assert "upgrade_missing_decoding_choices(items)" in recovery
    assert "self.db.commit()" in recovery
    assert "self.sessions.latest_active(user_id)" in recovery
    assert "self.sessions.active_by_id(session_id)" in recovery
    assert "class PhonicsSessionRepository" in repository


def test_phonics_facade_delegates_dashboard_read_models_without_eager_allocation():
    facade = (PROJECT_ROOT / "backend" / "app" / "services" / "phonics_service.py").read_text()
    projector = (
        PROJECT_ROOT / "backend" / "app" / "services" / "phonics_dashboard.py"
    ).read_text()
    pronunciation = (
        PROJECT_ROOT / "backend" / "app" / "services" / "phonics_pronunciation.py"
    ).read_text()

    assert "PhonicsDashboardProjector(" in facade
    assert "PhonicsPronunciationService(self.db).summary(user_id)" in facade
    assert ").record_attempt(" in facade
    assert ").dashboard(user_id, daily_goal)" in facade
    assert ").progress(user_id, curriculum_units)" in facade
    assert "self.dashboard_projector =" not in facade
    assert "def _study_streak(" not in facade
    assert "def _weekly_report(" not in facade
    assert "def _recent_accuracy(" not in facade
    assert "def _recommendation(" not in facade
    assert "PhonicsCertificationEvidence" not in facade
    assert "PhonicsDailyActivity" not in facade
    assert "PhonicsPronunciationAttempt" not in facade
    assert "class PhonicsDashboardProjector" in projector
    assert "PhonicsFoundationService(self.db).get_status(user_id)" in projector
    assert "self.progress_reader.skill_evidence(user_id)" in projector
    assert "self.db.commit()" not in projector
    assert "PhonicsPronunciationService(self.db).summary(user_id)" in projector
    assert "class PhonicsPronunciationService" in pronunciation
    assert "def record_attempt(" in pronunciation
    assert "def summary(" in pronunciation
    assert "self.db.commit()" in pronunciation


def test_phonics_facade_delegates_repair_evaluation_and_completion_summary():
    facade = (PROJECT_ROOT / "backend" / "app" / "services" / "phonics_service.py").read_text()
    submission = (
        PROJECT_ROOT
        / "backend"
        / "app"
        / "services"
        / "phonics_answer_submission.py"
    ).read_text()
    evaluator = (
        PROJECT_ROOT
        / "backend"
        / "app"
        / "services"
        / "phonics_session_evaluator.py"
    ).read_text()

    assert "PhonicsAnswerSubmissionService(" in facade
    assert ").submit(" in facade
    assert "PhonicsSessionEvaluator(" not in facade
    assert "PhonicsSessionEvaluator(" in submission
    assert "PhonicsSessionEvaluator.adjust_independent_check_feedback(" in submission
    assert ").apply_repair(" in submission
    assert "PhonicsSessionEvaluator.build_summary(" in submission
    assert "copy.deepcopy(" not in facade
    assert "def _build_repair_exit_check(" not in facade
    assert "def _build_session_summary(" not in facade
    assert "class PhonicsSessionEvaluator" in evaluator
    assert "class PhonicsAnswerSubmissionService" in submission
    assert "self.progress_writer = PhonicsProgressWriter(db)" in submission
    assert "self.sessions.active_for_submission(user_id, session_id)" in submission
    assert "PhonicsStudySession" not in submission
    assert "json.loads(" not in submission
    assert "self.word_selector = PhonicsWordSelector(" in evaluator
    assert "def adjust_independent_check_feedback(" in evaluator
    assert "def apply_repair(" in evaluator
    assert "lesson_builder.build_item(" in evaluator
    assert "def build_summary(" in evaluator
    assert "self.db.commit()" not in evaluator


def test_public_api_exposes_only_current_protected_admin_and_phonics_routes():
    paths = set(app.openapi()["paths"])
    forbidden = {
        "/api/characters/",
        "/api/learning/session",
        "/api/progress/dashboard",
        "/api/study/session/start",
        "/test/levels",
        "/api/admin/users/{user_id}/toggle-admin",
        "/api/admin/learning/records/all",
        "/api/admin/recycle-bin",
        "/api/users/level-up",
    }
    assert paths.isdisjoint(forbidden)
    assert "/api/admin/users/{user_id}" in paths

    assert "/api/phonics/curriculum" in paths
    assert "/api/admin/users" in paths
