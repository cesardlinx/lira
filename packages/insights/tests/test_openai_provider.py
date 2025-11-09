"""
Unit tests for OpenAIInsightProvider questions extraction
"""

import json
from unittest.mock import MagicMock, patch

import pytest
from insights.openai_provider import OpenAIInsightProvider


@pytest.fixture
def mock_openai_client():
    """Mock OpenAI client"""
    with patch("insights.openai_provider.OpenAI") as MockClient:
        mock_instance = MockClient.return_value
        mock_completions = MagicMock()
        mock_instance.chat.completions = mock_completions

        # Mock successful response with questions
        mock_response = MagicMock()
        mock_choice = MagicMock()
        mock_message = MagicMock()
        mock_message.content = json.dumps(
            {
                "summary": {
                    "bullets": ["Point 1", "Point 2"],
                    "paragraph": "Summary paragraph",
                },
                "chapters": [],
                "technologies": [],
                "key_moments": [],
                "recruiter_signals": [],
                "questions": [
                    {"question": "What is your experience with Python?", "t_start": 10.5},
                    {
                        "question": "Can you explain your approach to testing?",
                        "t_start": 45.0,
                    },
                ],
            }
        )
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_completions.create.return_value = mock_response

        yield mock_instance


@pytest.fixture
def insights_provider(mock_openai_client):
    """Create an OpenAIInsightProvider instance with mocked client"""
    return OpenAIInsightProvider(api_key="test_key")


def test_analyze_includes_questions_in_prompt(insights_provider, mock_openai_client):
    """Test that the prompt includes questions extraction instructions"""
    transcript = [
        {
            "speaker": "S0",
            "t_start": 10.5,
            "t_end": 15.0,
            "text": "What is your experience with Python?",
        },
        {
            "speaker": "S1",
            "t_start": 15.0,
            "t_end": 25.0,
            "text": "I have 5 years of experience.",
        },
    ]

    insights_provider.analyze(transcript, language="en")

    # Verify the API was called
    assert mock_openai_client.chat.completions.create.called

    # Get the call arguments
    call_args = mock_openai_client.chat.completions.create.call_args
    messages = call_args[1]["messages"]

    # Find the user message (prompt)
    user_message = next(msg for msg in messages if msg["role"] == "user")
    prompt = user_message["content"]

    # Verify questions instructions are in the prompt
    assert "QUESTIONS ASKED" in prompt
    assert "question" in prompt.lower()
    assert "t_start" in prompt
    assert "interviewer" in prompt.lower()


def test_analyze_returns_questions_english(insights_provider, mock_openai_client):
    """Test that analyze returns questions in English"""
    transcript = [
        {
            "speaker": "S0",
            "t_start": 10.5,
            "t_end": 15.0,
            "text": "What is your experience with Python?",
        },
        {
            "speaker": "S1",
            "t_start": 15.0,
            "t_end": 25.0,
            "text": "I have 5 years of experience.",
        },
    ]

    result = insights_provider.analyze(transcript, language="en")

    # Verify questions are in the result
    assert "questions" in result
    assert isinstance(result["questions"], list)
    assert len(result["questions"]) == 2

    # Verify question structure
    question = result["questions"][0]
    assert "question" in question
    assert "t_start" in question
    assert isinstance(question["question"], str)
    assert isinstance(question["t_start"], (int, float))
    assert question["t_start"] >= 0


def test_analyze_returns_questions_spanish(insights_provider, mock_openai_client):
    """Test that analyze includes language conditioning for Spanish"""
    # Mock Spanish response
    mock_openai_client.chat.completions.create.return_value.choices[
        0
    ].message.content = json.dumps(
        {
            "summary": {
                "bullets": ["Punto 1", "Punto 2"],
                "paragraph": "Párrafo de resumen",
            },
            "chapters": [],
            "technologies": [],
            "key_moments": [],
            "recruiter_signals": [],
            "questions": [
                {"question": "¿Cuál es tu experiencia con Python?", "t_start": 10.5},
                {
                    "question": "¿Puedes explicar tu enfoque para las pruebas?",
                    "t_start": 45.0,
                },
            ],
        }
    )

    transcript = [
        {
            "speaker": "S0",
            "t_start": 10.5,
            "t_end": 15.0,
            "text": "¿Cuál es tu experiencia con Python?",
        },
        {
            "speaker": "S1",
            "t_start": 15.0,
            "t_end": 25.0,
            "text": "Tengo 5 años de experiencia.",
        },
    ]

    result = insights_provider.analyze(transcript, language="es")

    # Verify questions are in Spanish
    assert "questions" in result
    assert len(result["questions"]) == 2
    assert "¿" in result["questions"][0]["question"]  # Spanish question mark

    # Verify prompt was conditioned for Spanish
    call_args = mock_openai_client.chat.completions.create.call_args
    messages = call_args[1]["messages"]
    user_message = next(msg for msg in messages if msg["role"] == "user")
    prompt = user_message["content"]

    assert "ESPAÑOL" in prompt or "español" in prompt.lower()


def test_analyze_empty_questions_list(insights_provider, mock_openai_client):
    """Test that analyze handles empty questions list gracefully"""
    # Mock response with no questions
    mock_openai_client.chat.completions.create.return_value.choices[
        0
    ].message.content = json.dumps(
        {
            "summary": {
                "bullets": ["Point 1"],
                "paragraph": "Summary",
            },
            "chapters": [],
            "technologies": [],
            "key_moments": [],
            "recruiter_signals": [],
            "questions": [],
        }
    )

    transcript = [
        {
            "speaker": "S0",
            "t_start": 0.0,
            "t_end": 10.0,
            "text": "Just a statement, no questions.",
        }
    ]

    result = insights_provider.analyze(transcript, language="en")

    assert "questions" in result
    assert isinstance(result["questions"], list)
    assert len(result["questions"]) == 0


def test_analyze_validates_question_structure(insights_provider, mock_openai_client):
    """Test that questions have required fields"""
    transcript = [
        {
            "speaker": "S0",
            "t_start": 10.5,
            "t_end": 15.0,
            "text": "What is your experience?",
        }
    ]

    result = insights_provider.analyze(transcript, language="en")

    # Each question must have both 'question' and 't_start'
    for question in result["questions"]:
        assert "question" in question, "Question must have 'question' field"
        assert "t_start" in question, "Question must have 't_start' field"
        assert (
            len(question["question"]) > 0
        ), "Question text must not be empty"
        assert question["t_start"] >= 0, "Timestamp must be non-negative"


def test_analyze_openai_api_failure(insights_provider, mock_openai_client):
    """Test that RuntimeError is raised on OpenAI API failure"""
    mock_openai_client.chat.completions.create.side_effect = Exception("API Error")

    transcript = [
        {
            "speaker": "S0",
            "t_start": 0.0,
            "t_end": 5.0,
            "text": "Test question?",
        }
    ]

    with pytest.raises(RuntimeError, match="OpenAI analysis failed: API Error"):
        insights_provider.analyze(transcript, language="en")

