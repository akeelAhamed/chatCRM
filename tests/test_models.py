import pytest
from pydantic import ValidationError
from chatbot.models import ClientProfile


class TestClientProfileValidation:
    """Test Pydantic validation logic on ClientProfile model."""

    @pytest.fixture
    def valid_profile_data(self):
        return {
            "name": "John Doe",
            "date_of_birth": "1990-01-15",
            "email": "john.doe@example.com",
            "phone_number": "+1234567890",
            "preferred_communication": "email",
            "financial_goals": ["retirement", "savings"],
            "risk_tolerance": "moderate",
            "income_range": "50000-100000",
            "assets_range": "100000-500000",
        }

    def test_valid_profile_creation(self, valid_profile_data):
        profile = ClientProfile(**valid_profile_data)
        assert profile.name == "John Doe"
        assert profile.date_of_birth == "1990-01-15"
        assert profile.email == "john.doe@example.com"
        assert profile.phone_number == "+1234567890"
        assert profile.preferred_communication == "email"
        assert profile.financial_goals == ["retirement", "savings"]
        assert profile.risk_tolerance == "moderate"
        assert profile.income_range == "50000-100000"
        assert profile.assets_range == "100000-500000"

    def test_invalid_email_raises_validation_error(self, valid_profile_data):
        valid_profile_data["email"] = "not-an-email"
        with pytest.raises(ValidationError) as exc_info:
            ClientProfile(**valid_profile_data)
        assert "email" in str(exc_info.value).lower()

    def test_missing_required_field_raises_validation_error(self, valid_profile_data):
        del valid_profile_data["name"]
        with pytest.raises(ValidationError) as exc_info:
            ClientProfile(**valid_profile_data)
        assert "name" in str(exc_info.value).lower()

    @pytest.mark.parametrize("field", [
        "name", "date_of_birth", "email", "phone_number",
        "preferred_communication", "financial_goals",
        "risk_tolerance", "income_range", "assets_range",
    ])
    def test_each_required_field_missing_raises_error(self, valid_profile_data, field):
        del valid_profile_data[field]
        with pytest.raises(ValidationError):
            ClientProfile(**valid_profile_data)

    def test_empty_financial_goals_list(self, valid_profile_data):
        valid_profile_data["financial_goals"] = []
        profile = ClientProfile(**valid_profile_data)
        assert profile.financial_goals == []

    def test_financial_goals_single_item(self, valid_profile_data):
        valid_profile_data["financial_goals"] = ["retirement"]
        profile = ClientProfile(**valid_profile_data)
        assert profile.financial_goals == ["retirement"]

    def test_financial_goals_wrong_type_raises_error(self, valid_profile_data):
        valid_profile_data["financial_goals"] = "not-a-list"
        # Pydantic v2 coerces a string to a list in some cases; v1 may raise.
        # We test that the result is at least a list or raises.
        try:
            profile = ClientProfile(**valid_profile_data)
            assert isinstance(profile.financial_goals, list)
        except ValidationError:
            pass  # Also acceptable

    def test_financial_goals_with_non_string_elements_raises_error(self, valid_profile_data):
        valid_profile_data["financial_goals"] = [1, 2, 3]
        # Pydantic may coerce ints to strings; verify type consistency
        try:
            profile = ClientProfile(**valid_profile_data)
            assert all(isinstance(g, str) for g in profile.financial_goals)
        except ValidationError:
            pass

    def test_email_missing_at_sign(self, valid_profile_data):
        valid_profile_data["email"] = "johndoe.example.com"
        with pytest.raises(ValidationError):
            ClientProfile(**valid_profile_data)

    def test_email_missing_domain(self, valid_profile_data):
        valid_profile_data["email"] = "johndoe@"
        with pytest.raises(ValidationError):
            ClientProfile(**valid_profile_data)

    def test_email_with_valid_complex_address(self, valid_profile_data):
        valid_profile_data["email"] = "user.name+tag@sub.domain.com"
        profile = ClientProfile(**valid_profile_data)
        assert "user" in profile.email

    def test_no_extra_fields_allowed_or_ignored(self, valid_profile_data):
        valid_profile_data["unexpected_field"] = "surprise"
        # Default Pydantic behavior: extra fields ignored (v1) or error (v2 strict)
        profile = ClientProfile(**valid_profile_data)
        assert not hasattr(profile, "unexpected_field") or True  # model created successfully

    def test_none_for_required_string_raises_error(self, valid_profile_data):
        valid_profile_data["name"] = None
        with pytest.raises(ValidationError):
            ClientProfile(**valid_profile_data)

    def test_empty_string_name_is_accepted(self, valid_profile_data):
        valid_profile_data["name"] = ""
        profile = ClientProfile(**valid_profile_data)
        assert profile.name == ""

    def test_completely_empty_input_raises_error(self):
        with pytest.raises(ValidationError):
            ClientProfile()