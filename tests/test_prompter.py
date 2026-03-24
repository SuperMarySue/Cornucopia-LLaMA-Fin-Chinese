# -*- coding:utf-8 -*-

"""
Unit tests for Prompter class
"""

import unittest
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.prompter import Prompter


class TestPrompter(unittest.TestCase):
    """Test cases for Prompter class"""

    def setUp(self):
        self.template_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates")

    def test_init_default_template(self):
        """Test initialization with default template (alpaca)"""
        prompter = Prompter()
        self.assertIsNotNone(prompter.template)
        self.assertEqual(prompter.template["description"], "Template used by Alpaca-LoRA.")

    def test_init_specific_template(self):
        """Test initialization with specific template name"""
        prompter = Prompter("fin_template")
        self.assertIsNotNone(prompter.template)
        self.assertEqual(prompter.template["description"], "Template used by Financial Instruction Tuning")

    def test_init_nonexistent_template(self):
        """Test initialization with non-existent template should raise ValueError"""
        with self.assertRaises(ValueError) as context:
            Prompter("nonexistent_template")
        self.assertIn("Can't read", str(context.exception))

    def test_generate_prompt_with_input(self):
        """Test generate_prompt with instruction and input"""
        prompter = Prompter("alpaca")
        instruction = "解释以下金融术语"
        input_text = "股票"
        result = prompter.generate_prompt(instruction, input=input_text)
        
        self.assertIn(instruction, result)
        self.assertIn(input_text, result)
        self.assertIn("### Instruction:", result)
        self.assertIn("### Input:", result)
        self.assertIn("### Response:", result)

    def test_generate_prompt_without_input(self):
        """Test generate_prompt with only instruction (no input)"""
        prompter = Prompter("alpaca")
        instruction = "什么是股票？"
        result = prompter.generate_prompt(instruction)
        
        self.assertIn(instruction, result)
        self.assertIn("### Instruction:", result)
        self.assertIn("### Response:", result)
        self.assertNotIn("### Input:", result)

    def test_generate_prompt_with_label(self):
        """Test generate_prompt with instruction, input and label"""
        prompter = Prompter("alpaca")
        instruction = "解释以下金融术语"
        input_text = "股票"
        label = "股票是公司所有权的凭证。"
        result = prompter.generate_prompt(instruction, input=input_text, label=label)
        
        self.assertIn(instruction, result)
        self.assertIn(input_text, result)
        self.assertIn(label, result)
        self.assertTrue(result.endswith(label))

    def test_generate_prompt_fin_template(self):
        """Test generate_prompt with fin_template"""
        prompter = Prompter("fin_template")
        instruction = "什么是基金？"
        result = prompter.generate_prompt(instruction)
        
        self.assertIn(instruction, result)
        self.assertIn("### 问题:", result)
        self.assertIn("### 回答:", result)
        self.assertIn("金融财经知识", result)

    def test_get_response(self):
        """Test get_response extracts response correctly"""
        prompter = Prompter("alpaca")
        instruction = "什么是股票？"
        response = "股票是公司所有权的凭证，代表持有者对公司的部分所有权。"
        
        full_output = prompter.generate_prompt(instruction, label=response)
        extracted = prompter.get_response(full_output)
        
        self.assertEqual(extracted, response)

    def test_get_response_fin_template(self):
        """Test get_response with fin_template"""
        prompter = Prompter("fin_template")
        instruction = "什么是基金？"
        response = "基金是一种集合投资工具。"
        
        full_output = prompter.generate_prompt(instruction, label=response)
        extracted = prompter.get_response(full_output)
        
        self.assertEqual(extracted, response)

    def test_verbose_mode(self):
        """Test verbose mode initialization"""
        prompter = Prompter(verbose=True)
        self.assertTrue(prompter._verbose)

    def test_alpaca_short_template(self):
        """Test alpaca_short template if exists"""
        short_template_path = os.path.join(self.template_dir, "alpaca_short.json")
        if os.path.exists(short_template_path):
            prompter = Prompter("alpaca_short")
            self.assertIsNotNone(prompter.template)
            instruction = "测试问题"
            result = prompter.generate_prompt(instruction)
            self.assertIn(instruction, result)

    def test_ori_template(self):
        """Test ori_template if exists"""
        ori_template_path = os.path.join(self.template_dir, "ori_template.json")
        if os.path.exists(ori_template_path):
            prompter = Prompter("ori_template")
            self.assertIsNotNone(prompter.template)


class TestPrompterEdgeCases(unittest.TestCase):
    """Edge case tests for Prompter class"""

    def test_empty_instruction(self):
        """Test with empty instruction"""
        prompter = Prompter()
        result = prompter.generate_prompt("")
        self.assertIsNotNone(result)
        self.assertIn("### Response:", result)

    def test_special_characters_in_instruction(self):
        """Test with special characters in instruction"""
        prompter = Prompter()
        instruction = "什么是股票？\n\t特殊字符测试！@#$%^&*()"
        result = prompter.generate_prompt(instruction)
        self.assertIn(instruction, result)

    def test_chinese_characters(self):
        """Test with Chinese characters"""
        prompter = Prompter("fin_template")
        instruction = "老年人理财好还是存定期好？"
        result = prompter.generate_prompt(instruction)
        self.assertIn(instruction, result)
        self.assertIn("### 问题:", result)

    def test_long_instruction(self):
        """Test with long instruction text"""
        prompter = Prompter()
        instruction = "这是一个很长的问题，" * 100
        result = prompter.generate_prompt(instruction)
        self.assertIn(instruction, result)

    def test_multiline_input(self):
        """Test with multiline input"""
        prompter = Prompter()
        instruction = "分析以下数据"
        input_text = "第一行数据\n第二行数据\n第三行数据"
        result = prompter.generate_prompt(instruction, input=input_text)
        self.assertIn(input_text, result)


def run_tests():
    """Run all tests and return results"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestPrompter))
    suite.addTests(loader.loadTestsFromTestCase(TestPrompterEdgeCases))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result


if __name__ == "__main__":
    print("=" * 70)
    print("Running Prompter Unit Tests")
    print("=" * 70)
    print()
    
    result = run_tests()
    
    print()
    print("=" * 70)
    print("Test Summary")
    print("=" * 70)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Skipped: {len(result.skipped)}")
    
    if result.wasSuccessful():
        print("\n✓ All tests passed!")
    else:
        print("\n✗ Some tests failed!")
        if result.failures:
            print("\nFailures:")
            for test, traceback in result.failures:
                print(f"  - {test}: {traceback}")
        if result.errors:
            print("\nErrors:")
            for test, traceback in result.errors:
                print(f"  - {test}: {traceback}")
    
    sys.exit(0 if result.wasSuccessful() else 1)
