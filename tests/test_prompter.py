# -*- coding:utf-8 -*-
"""
Unit tests for Prompter class.
"""
"""
Unit tests for Prompter class.
"""

import os
import sys
import unittest
from unittest.mock import patch, MagicMock

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.prompter import Prompter


class TestPrompter(unittest.TestCase):
    """Test cases for Prompter class."""

    def test_init_with_default_template(self):
        """Test Prompter initialization with default template."""
        prompter = Prompter("fin_template")
        self.assertIsNotNone(prompter.template)
        self.assertIn("prompt_input", prompter.template)
        self.assertIn("prompt_no_input", prompter.template)
        self.assertIn("response_split", prompter.template)

    def test_init_with_invalid_template(self):
        """Test Prompter initialization with invalid template."""
        with self.assertRaises(ValueError):
            Prompter("non_existent_template")

    def test_generate_prompt_with_input(self):
        """Test generate_prompt method with input."""
        prompter = Prompter("fin_template")
        instruction = "什么是股票？"
        input_text = "请简单解释"
        result = prompter.generate_prompt(instruction, input_text)
        self.assertIn(instruction, result)
        self.assertIn("### 问题:", result)
        self.assertIn("### 回答:", result)

    def test_generate_prompt_without_input(self):
        """Test generate_prompt method without input."""
        prompter = Prompter("fin_template")
        instruction = "什么是基金？"
        result = prompter.generate_prompt(instruction)
        self.assertIn(instruction, result)
        self.assertIn("### 问题:", result)
        self.assertIn("### 回答:", result)

    def test_generate_prompt_with_label(self):
        """Test generate_prompt method with label."""
        prompter = Prompter("fin_template")
        instruction = "什么是债券？"
        label = "债券是一种金融工具..."
        result = prompter.generate_prompt(instruction, label=label)
        self.assertIn(instruction, result)
        self.assertIn(label, result)

    def test_get_response(self):
        """Test get_response method."""
        prompter = Prompter("fin_template")
        output = "### 回答: 这是回答内容"
        result = prompter.get_response(output)
        self.assertEqual(result, "这是回答内容")

    def test_get_response_with_multiple_lines(self):
        """Test get_response method with multiple lines."""
        prompter = Prompter("fin_template")
        output = "前缀内容\n### 回答: 这是第一行回答\n这是第二行回答"
        result = prompter.get_response(output)
        self.assertEqual(result, "这是第一行回答\n这是第二行回答")

    def test_alpaca_template(self):
        """Test with alpaca template."""
        prompter = Prompter("alpaca")
        instruction = "What is AI?"
        result = prompter.generate_prompt(instruction)
        self.assertIn(instruction, result)
        self.assertIn("### Instruction:", result)
        self.assertIn("### Response:", result)

    def test_verbose_mode(self):
        """Test verbose mode output."""
        with patch('builtins.print') as mock_print:
            prompter = Prompter("fin_template", verbose=True)
            prompter.generate_prompt("test")
            mock_print.assert_called()


if __name__ == '__main__':
    unittest.main(verbosity=2)
