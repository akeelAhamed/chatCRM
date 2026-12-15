import pytest
from unittest.mock import patch, mock_open
from src.chatbot.prompt_engine import load_prompts


class TestLoadPrompts:
    def test_load_prompts_happy_path(self):
        yaml_content = "greeting: Hello\nfarewell: Goodbye\n"
        with patch("builtins.open", mock_open(read_data=yaml_content)):
            result = load_prompts("prompts.yaml")
        assert result == {"greeting": "Hello", "farewell": "Goodbye"}

    def test_load_prompts_nested_yaml(self):
        yaml_content = "prompts:\n  greeting: Hello\n  farewell: Goodbye\n"
        with patch("builtins.open", mock_open(read_data=yaml_content)):
            result = load_prompts("prompts.yaml")
        assert result == {"prompts": {"greeting": "Hello", "farewell": "Goodbye"}}

    def test_load_prompts_list_yaml(self):
        yaml_content = "- one\n- two\n- three\n"
        with patch("builtins.open", mock_open(read_data=yaml_content)):
            result = load_prompts("prompts.yaml")
        assert result == ["one", "two", "three"]

    def test_load_prompts_empty_file_returns_none(self):
        with patch("builtins.open", mock_open(read_data="")):
            result = load_prompts("empty.yaml")
        assert result is None

    def test_load_prompts_file_not_found_raises(self):
        with pytest.raises(FileNotFoundError):
            load_prompts("/nonexistent/path/prompts.yaml")

    def test_load_prompts_invalid_yaml_raises(self):
        # Malformed YAML that should cause a parsing error
        invalid_yaml = ":\n  - :\n    bad:: yaml::: {[["
        with patch("builtins.open", mock_open(read_data=invalid_yaml)):
            with pytest.raises(Exception):
                load_prompts("bad.yaml")

    def test_load_prompts_opens_file_with_correct_path(self):
        yaml_content = "key: value\n"
        m = mock_open(read_data=yaml_content)
        with patch("builtins.open", m):
            load_prompts("/some/specific/path.yaml")
        m.assert_called_once_with("/some/specific/path.yaml", "r")

    def test_load_prompts_unicode_content(self):
        yaml_content = "greeting: こんにちは\nemoji: 🚀\n"
        with patch("builtins.open", mock_open(read_data=yaml_content)):
            result = load_prompts("unicode.yaml")
        assert result == {"greeting": "こんにちは", "emoji": "🚀"}

    def test_load_prompts_numeric_values(self):
        yaml_content = "timeout: 30\nretries: 3\nenabled: true\n"
        with patch("builtins.open", mock_open(read_data=yaml_content)):
            result = load_prompts("config.yaml")
        assert result == {"timeout": 30, "retries": 3, "enabled": True}