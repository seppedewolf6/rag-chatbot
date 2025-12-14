# # tests/test_gemini_llm.py
#
# import pytest
# from unittest.mock import patch, MagicMock
# from app.application.gemini_llm import generate_answer_gemini, create_meta_data
#
#
# # -------------------------------------------------------------------------
# # PATCH FIXTURE
# # -------------------------------------------------------------------------
#
# @pytest.fixture
# def mock_gemini_client():
#     with patch("app.application.gemini_llm.gemini_client") as mock_client:
#         yield mock_client
#
#
# # -------------------------------------------------------------------------
# # GENERATE_ANSWER_GEMINI TESTS
# # -------------------------------------------------------------------------
#
# def test_generate_answer_gemini_returns_text(mock_gemini_client):
#     """Test dat generate_answer_gemini de text van de API teruggeeft."""
#     # ARRANGE
#     question = "Wat zijn de regels van schaken?"
#     context = "Schaken is een bordspel voor 2 spelers."
#
#     mock_response = MagicMock()
#     mock_response.text = "Dit zijn de regels van schaken."
#     mock_gemini_client.models.generate_content.return_value = mock_response
#
#     # ACT
#     result = generate_answer_gemini(question, context)
#
#     # ASSERT
#     assert result == "Dit zijn de regels van schaken."
#     mock_gemini_client.models.generate_content.assert_called_once()
#     called_args = mock_gemini_client.models.generate_content.call_args[1]
#     assert called_args["model"] == "gemma-3-4b-it"
#     assert context in called_args["contents"]
#     assert question in called_args["contents"]
#
#
# def test_generate_answer_gemini_connection_error(mock_gemini_client):
#     """Test dat een verbinding/fout met het model correct wordt afgehandeld."""
#     # ARRANGE
#     question = "Wat zijn de regels van schaken?"
#     context = "Schaken is een bordspel voor 2 spelers."
#     mock_gemini_client.models.generate_content.side_effect = ConnectionError("Model niet beschikbaar")
#
#     # ACT & ASSERT
#     with pytest.raises(ConnectionError, match="Model niet beschikbaar"):
#         generate_answer_gemini(question, context)
#
#
# # -------------------------------------------------------------------------
# # CREATE_META_DATA TESTS
# # -------------------------------------------------------------------------
#
# def test_create_meta_data_returns_text(mock_gemini_client):
#     """Test dat create_meta_data de text van de API teruggeeft."""
#     # ARRANGE
#     firstpage = "Titel van het document\nIntroductie tekst..."
#     mock_response = MagicMock()
#     mock_response.text = "Titel van het document"
#     mock_gemini_client.models.generate_content.return_value = mock_response
#
#     # ACT
#     result = create_meta_data(firstpage)
#
#     # ASSERT
#     assert result == "Titel van het document"
#     mock_gemini_client.models.generate_content.assert_called_once()
#     called_args = mock_gemini_client.models.generate_content.call_args[1]
#     assert called_args["model"] == "gemma-3-4b-it"
#     assert firstpage in called_args["contents"]
#
#
# def test_create_meta_data_connection_error(mock_gemini_client):
#     """Test dat een verbinding/fout met het model correct wordt afgehandeld."""
#     # ARRANGE
#     firstpage = "Titel van het document\nIntroductie tekst..."
#     mock_gemini_client.models.generate_content.side_effect = ConnectionError("Model niet beschikbaar")
#
#     # ACT & ASSERT
#     with pytest.raises(ConnectionError, match="Model niet beschikbaar"):
#         create_meta_data(firstpage)
