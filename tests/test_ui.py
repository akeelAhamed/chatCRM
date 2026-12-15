import pytest
from unittest.mock import patch, MagicMock
import json


class TestProcessInput:
    """Tests for the process_input function."""

    @patch("ui.system_prompt", "You are a financial advisor assistant.")
    @patch("ui.client")
    def test_happy_path_returns_json_string(self, mock_client):
        """process_input should return a JSON-formatted string from the model response."""
        mock_profile = MagicMock()
        mock_profile.json.return_value = json.dumps({"name": "John Doe", "age": 30}, indent=2)
        mock_client.chat.completions.create.return_value = mock_profile

        from ui import process_input

        result = process_input("My name is John Doe and I am 30 years old.")

        assert isinstance(result, str)
        parsed = json.loads(result)
        assert parsed["name"] == "John Doe"
        assert parsed["age"] == 30

    @patch("ui.system_prompt", "You are a financial advisor assistant.")
    @patch("ui.client")
    def test_calls_openai_with_correct_messages(self, mock_client):
        """process_input should pass the system prompt and user input to the API."""
        mock_profile = MagicMock()
        mock_profile.json.return_value = "{}"
        mock_client.chat.completions.create.return_value = mock_profile

        from ui import process_input

        user_text = "I need financial advice."
        process_input(user_text)

        mock_client.chat.completions.create.assert_called_once()
        call_kwargs = mock_client.chat.completions.create.call_args[1]
        assert call_kwargs["model"] == "gpt-4"
        messages = call_kwargs["messages"]
        assert len(messages) == 2
        assert messages[0]["role"] == "system"
        assert messages[0]["content"] == "You are a financial advisor assistant."
        assert messages[1]["role"] == "user"
        assert messages[1]["content"] == user_text

    @patch("ui.system_prompt", "You are a financial advisor assistant.")
    @patch("ui.client")
    def test_passes_client_profile_as_response_model(self, mock_client):
        """process_input should use ClientProfile as the response_model."""
        mock_profile = MagicMock()
        mock_profile.json.return_value = "{}"
        mock_client.chat.completions.create.return_value = mock_profile

        from ui import process_input, ClientProfile

        process_input("Some input")

        call_kwargs = mock_client.chat.completions.create.call_args[1]
        assert call_kwargs["response_model"] is ClientProfile

    @patch("ui.system_prompt", "You are a financial advisor assistant.")
    @patch("ui.client")
    def test_empty_input(self, mock_client):
        """process_input should still call the API even with empty input."""
        mock_profile = MagicMock()
        mock_profile.json.return_value = json.dumps({}, indent=2)
        mock_client.chat.completions.create.return_value = mock_profile

        from ui import process_input

        result = process_input("")

        mock_client.chat.completions.create.assert_called_once()
        messages = mock_client.chat.completions.create.call_args[1]["messages"]
        assert messages[1]["content"] == ""
        assert isinstance(result, str)

    @patch("ui.system_prompt", "You are a financial advisor assistant.")
    @patch("ui.client")
    def test_api_error_propagates(self, mock_client):
        """process_input should propagate exceptions from the OpenAI client."""
        mock_client.chat.completions.create.side_effect = Exception("API rate limit exceeded")

        from ui import process_input

        with pytest.raises(Exception, match="API rate limit exceeded"):
            process_input("Hello")

    @patch("ui.system_prompt", "You are a financial advisor assistant.")
    @patch("ui.client")
    def test_json_serialization_called_with_indent(self, mock_client):
        """process_input should call .json(indent=2) on the response object."""
        mock_profile = MagicMock()
        mock_profile.json.return_value = '{\n  "name": "Alice"\n}'
        mock_client.chat.completions.create.return_value = mock_profile

        from ui import process_input

        result = process_input("My name is Alice")

        mock_profile.json.assert_called_once_with(indent=2)
        assert result == '{\n  "name": "Alice"\n}'

    @patch("ui.system_prompt", "You are a financial advisor assistant.")
    @patch("ui.client")
    def test_long_input_text(self, mock_client):
        """process_input should handle very long user input strings."""
        mock_profile = MagicMock()
        mock_profile.json.return_value = "{}"
        mock_client.chat.completions.create.return_value = mock_profile

        from ui import process_input

        long_input = "A" * 10000
        process_input(long_input)

        messages = mock_client.chat.completions.create.call_args[1]["messages"]
        assert messages[1]["content"] == long_input

    @patch("ui.system_prompt", "You are a financial advisor assistant.")
    @patch("ui.client")
    def test_special_characters_in_input(self, mock_client):
        """process_input should handle special characters and unicode."""
        mock_profile = MagicMock()
        mock_profile.json.return_value = "{}"
        mock_client.chat.completions.create.return_value = mock_profile

        from ui import process_input

        special_input = "名前は太郎です。年齢は25歳。\n\t<script>alert('xss')</script>"
        process_input(special_input)

        messages = mock_client.chat.completions.create.call_args[1]["messages"]
        assert messages[1]["content"] == special_input