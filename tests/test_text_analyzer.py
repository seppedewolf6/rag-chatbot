# tests/test_text_analyzer.py

from app.application.text_analyzer import extract_game_name_from_question, extract_title_and_intro


def test_extract_game_name_valid_question():
    """Test dat de functie een correct gamenaam keyword herkent."""
    # ARRANGE
    question = "Wat zijn de regels van Chess?"

    # ACT
    result = extract_game_name_from_question(question)

    # ASSERT
    assert result == "chess"


def test_extract_game_name_invalid_question():
    """Test dat de functie None teruggeeft bij geen match."""
    # ARRANGE
    question = "Wat is de kleur van de lucht?"

    # ACT
    result = extract_game_name_from_question(question)

    # ASSERT
    assert result is None


def test_extract_game_name_empty_question():
    """Test dat een lege vraag None teruggeeft."""
    # ARRANGE
    question = ""

    # ACT
    result = extract_game_name_from_question(question)

    # ASSERT
    assert result is None


def test_extract_title_and_intro_valid_text():
    """Test een normaal voorbeeld met titel en intro."""
    # ARRANGE
    first_page_text = """Titel van het document
Introductie tekst van het document.
Meer uitleg volgt."""
    expected = "Titel van het document\n\nIntroductie tekst van het document. Meer uitleg volgt."

    # ACT
    result = extract_title_and_intro(first_page_text)

    # ASSERT
    assert result == expected


def test_extract_title_and_intro_no_title():
    """Test tekst zonder duidelijke titel retourneert lege string of minimale content."""
    # ARRANGE
    first_page_text = "\n   \n"

    # ACT
    result = extract_title_and_intro(first_page_text)

    # ASSERT
    assert result == ""
