from src.config.settings import settings


def test_configuration_loads():
    assert settings.environment == "development"
    assert settings.log_level == "INFO"
    assert settings.max_retries == 3
    assert settings.request_timeout == 30