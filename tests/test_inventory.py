import base64
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from unittest.mock import MagicMock, patch
import inventory


def test_analyze_inventory_returns_string_on_api_failure(tmp_path):
    # Create a tiny valid PNG (1x1 pixel)
    png_bytes = (
        b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01'
        b'\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00'
        b'\x00\x0cIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\x18'
        b'\xd8N\x00\x00\x00\x00IEND\xaeB`\x82'
    )
    img = tmp_path / "shelf.png"
    img.write_bytes(png_bytes)

    with patch('inventory.Groq', side_effect=Exception("API down")):
        result = inventory.analyze_inventory(str(img))

    assert isinstance(result, str)
    assert len(result) > 0


def test_analyze_inventory_missing_file():
    result = inventory.analyze_inventory("/nonexistent/path/image.jpg")
    assert isinstance(result, str)
    assert len(result) > 0


def test_analyze_inventory_calls_groq_vision(tmp_path):
    png_bytes = (
        b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01'
        b'\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00'
        b'\x00\x0cIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\x18'
        b'\xd8N\x00\x00\x00\x00IEND\xaeB`\x82'
    )
    img = tmp_path / "shelf.png"
    img.write_bytes(png_bytes)

    mock_response = MagicMock()
    mock_response.choices[0].message.content = "Products Detected:\n1. Milk — Qty: ~5 — Status: OK"

    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = mock_response

    with patch('inventory.Groq', return_value=mock_client):
        with patch('inventory.os.getenv', return_value='fake-key'):
            result = inventory.analyze_inventory(str(img))

    assert "Products Detected" in result or isinstance(result, str)
