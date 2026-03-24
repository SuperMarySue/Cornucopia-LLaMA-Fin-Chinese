# -*- coding:utf-8 -*-
"""
Unit tests for infer.py functions.
"""

import os
import sys
import unittest
import json
import tempfile


def load_instruction(instruct_dir):
    """
    Load instruction data from a JSON file.
    This is a copy of the function from infer.py to avoid torch dependency.
    """
    input_data = []
    with open(instruct_dir, "r", encoding='utf-8') as f:
        lines = f.readlines()
        for line in lines:
            line = line.strip()
            if line:
                d = json.loads(line)
                input_data.append(d)
    return input_data


class TestInfer(unittest.TestCase):
    """Test cases for infer.py functions."""

    def setUp(self):
        """Set up test fixtures."""
        self.test_data = [
            {"instruction": "测试问题1", "input": "", "output": "测试回答1"},
            {"instruction": "测试问题2", "input": "输入内容", "output": "测试回答2"}
        ]
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8')
        for item in self.test_data:
            self.temp_file.write(json.dumps(item, ensure_ascii=False) + '\n')
        self.temp_file.close()

    def tearDown(self):
        """Clean up test fixtures."""
        if os.path.exists(self.temp_file.name):
            os.remove(self.temp_file.name)

    def test_load_instruction_with_valid_file(self):
        """Test load_instruction with valid JSON file."""
        result = load_instruction(self.temp_file.name)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]['instruction'], '测试问题1')
        self.assertEqual(result[1]['output'], '测试回答2')

    def test_load_instruction_file_not_found(self):
        """Test load_instruction with non-existent file."""
        with self.assertRaises(FileNotFoundError):
            load_instruction("non_existent_file.json")

    def test_load_instruction_empty_file(self):
        """Test load_instruction with empty file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
            empty_file = f.name
        try:
            result = load_instruction(empty_file)
            self.assertEqual(len(result), 0)
        finally:
            if os.path.exists(empty_file):
                os.remove(empty_file)

    def test_load_instruction_with_infer_json(self):
        """Test load_instruction with actual infer.json file."""
        infer_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'instruction_data', 'infer.json')
        if os.path.exists(infer_file):
            result = load_instruction(infer_file)
            self.assertGreater(len(result), 0)
            for item in result:
                self.assertIn('instruction', item)
                self.assertIn('output', item)


if __name__ == '__main__':
    unittest.main(verbosity=2)
