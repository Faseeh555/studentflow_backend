from app.text import clean_text


def test_clean_text_preserves_tech_tokens():
    assert clean_text("C++, C#, .NET, Node.js.") == "c++ c# .net node.js"
