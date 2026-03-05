import importlib
import pytest
import zero_to_sixty
from config import Config


class DummyResponse:
     # Dummy response object returned by DummyModel.generate_content.
    def __init__(self, text: str):
        self.text = text


class DummyModel:
    #  Dummy Gemini model that captures prompts and generation configs for testing.

    def __init__(self):
        self.last_prompt = None             
        self.last_generation_config = None  

    def generate_content(self, prompt, generation_config=None):
        self.last_prompt = prompt                        
        self.last_generation_config = generation_config  
        return DummyResponse("Mock_review_result")       


@pytest.fixture
def patched_module(monkeypatch):
    # Any test that needs the patched module just adds 'patched_module' as a parameter — pytest injects it automatically.
    # fake env vars : monkeypatch resets these after each test

    monkeypatch.setenv("GEMINI_API_KEY",      "DUMMY_KEY_FOR_TESTS")
    monkeypatch.setenv("GEMINI_MODEL",        "models/gemini-2.5-flash")
    monkeypatch.setenv("TEMPERATURE",         "0.2")
    monkeypatch.setenv("MAX_OUTPUT_TOKENS",   "2048")

    # reload so the module reads the new env vars
    importlib.reload(zero_to_sixty)

    # swap real model for dummy and send both back to the test
    dummy = DummyModel()
    monkeypatch.setattr(zero_to_sixty, "model", dummy)
    return zero_to_sixty, dummy



class TestConfig:
    def test_config_has_required_attributes(self):
        assert hasattr(Config, "GEMINI_API_KEY")
        assert hasattr(Config, "GEMINI_MODEL")
        assert hasattr(Config, "TEMPERATURE")
        assert hasattr(Config, "MAX_OUTPUT_TOKENS")

    def test_validate_config_fails_without_key(self):
        # raise error if GEMINI_API_KEY is missing or empty    
        original_key = Config.GEMINI_API_KEY
        try:
            Config.GEMINI_API_KEY = ""
            with pytest.raises(ValueError, match="GEMINI_API_KEY"):
                Config.validate_config()
        finally:
            Config.GEMINI_API_KEY = original_key
    
    def test_validate_config_succeeds_with_key(self):
        # return True when API key is present
        from config import Config
        
        original_key = Config.GEMINI_API_KEY
        try:
            Config.GEMINI_API_KEY = "fake-key-for-testing"
            result = Config.validate_config()
            assert result is True
        finally:
            Config.GEMINI_API_KEY = original_key


@pytest.mark.parametrize(
    "snippet",          
    [
        # Snippet 1: this is a typo bug
        'person = "Alice"\nprint("Hello,", pearson)',

        # Snippet 2: inefficiency issue
        (
            "def sum_list(numbers):\n"
            "    total = 0\n"
            "    for i in range(len(numbers)):\n"
            "        total = total + numbers[i]\n"
            "    return total"
        ),

        # Snippet 3: security issue - hardcoded password 
        (
            'password = "admin123"\n\n'
            "def login(user_password):\n"
            "    if password == user_password:\n"
            "        return True"
        ),
    ],
    
    ids=["typo_bug", "inefficiency", "security_issue"],)


def test_analyze_code_each_snippet(monkeypatch, snippet):

    # pytest calls this function 3 times - once per snippet.
    # temporarily setting an environment variable for this test only using setenv
    # temporarily replaces zero_to_sixty.model with our dummy using setattr . Both are automatically undone after the test finishes.    
    
    monkeypatch.setenv("GEMINI_API_KEY",      "DUMMY_KEY_FOR_TESTS")
    monkeypatch.setenv("GEMINI_MODEL",        "models/gemini-2.5-flash")
    monkeypatch.setenv("TEMPERATURE",         "0.2")
    monkeypatch.setenv("MAX_OUTPUT_TOKENS",   "2048")

    
    importlib.reload(zero_to_sixty)          

    # injecting dummy model to capture the prompt
    dummy = DummyModel()
    monkeypatch.setattr(zero_to_sixty, "model", dummy)  

    result = zero_to_sixty.analyze_code(snippet)

    assert result == "Mock_review_result"
    assert snippet in dummy.last_prompt

    assert dummy.last_generation_config["temperature"] == zero_to_sixty.Config.TEMPERATURE
    assert dummy.last_generation_config["max_output_tokens"] == zero_to_sixty.Config.MAX_OUTPUT_TOKENS
    assert dummy.last_prompt is not None

