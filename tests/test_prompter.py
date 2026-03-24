# -*- coding:utf-8 -*-

"""
测试 Prompter 类的功能
"""

import unittest
import json
import os
import tempfile
import shutil
from utils.prompter import Prompter


class TestPrompter(unittest.TestCase):
    """测试 Prompter 类的各种功能"""

    @classmethod
    def setUpClass(cls):
        """创建临时模板目录和测试模板文件"""
        cls.temp_dir = tempfile.mkdtemp()
        cls.templates_dir = os.path.join(cls.temp_dir, "templates")
        os.makedirs(cls.templates_dir)

        # 创建测试用的模板文件
        cls.test_template = {
            "description": "Test template for unit testing",
            "prompt_input": "Instruction: {instruction}\nInput: {input}\nResponse: ",
            "prompt_no_input": "Instruction: {instruction}\nResponse: ",
            "response_split": "Response:"
        }

        cls.test_template_path = os.path.join(cls.templates_dir, "test_template.json")
        with open(cls.test_template_path, 'w', encoding='utf-8') as f:
            json.dump(cls.test_template, f, ensure_ascii=False)

        # 保存原始工作目录
        cls.original_cwd = os.getcwd()
        # 切换到临时目录
        os.chdir(cls.temp_dir)

    @classmethod
    def tearDownClass(cls):
        """清理临时文件"""
        os.chdir(cls.original_cwd)
        shutil.rmtree(cls.temp_dir)

    def test_init_with_default_template(self):
        """测试默认模板初始化"""
        # 复制 alpaca 模板到临时目录
        alpaca_template = {
            "description": "Template used by Alpaca-LoRA.",
            "prompt_input": "Below is an instruction that describes a task, paired with an input that provides further context. Write a response that appropriately completes the request.\n\n### Instruction:\n{instruction}\n\n### Input:\n{input}\n\n### Response:\n",
            "prompt_no_input": "Below is an instruction that describes a task. Write a response that appropriately completes the request.\n\n### Instruction:\n{instruction}\n\n### Response:\n",
            "response_split": "### Response:"
        }
        alpaca_path = os.path.join(self.templates_dir, "alpaca.json")
        with open(alpaca_path, 'w', encoding='utf-8') as f:
            json.dump(alpaca_template, f, ensure_ascii=False)

        prompter = Prompter()
        self.assertEqual(prompter.template["description"], "Template used by Alpaca-LoRA.")

    def test_init_with_custom_template(self):
        """测试自定义模板初始化"""
        prompter = Prompter(template_name="test_template")
        self.assertEqual(prompter.template["description"], "Test template for unit testing")

    def test_init_with_nonexistent_template(self):
        """测试不存在的模板应该抛出 ValueError"""
        with self.assertRaises(ValueError) as context:
            Prompter(template_name="nonexistent")
        self.assertIn("Can't read", str(context.exception))

    def test_generate_prompt_with_input(self):
        """测试带 input 参数的 generate_prompt"""
        prompter = Prompter(template_name="test_template")
        instruction = "计算两个数的和"
        input_text = "2 + 3"

        result = prompter.generate_prompt(instruction, input_text)

        self.assertIn("Instruction: 计算两个数的和", result)
        self.assertIn("Input: 2 + 3", result)
        self.assertIn("Response:", result)

    def test_generate_prompt_without_input(self):
        """测试不带 input 参数的 generate_prompt"""
        prompter = Prompter(template_name="test_template")
        instruction = "你好"

        result = prompter.generate_prompt(instruction)

        self.assertIn("Instruction: 你好", result)
        self.assertIn("Response:", result)
        self.assertNotIn("Input:", result)

    def test_generate_prompt_with_label(self):
        """测试带 label 参数的 generate_prompt"""
        prompter = Prompter(template_name="test_template")
        instruction = "你好"
        label = "你好！有什么我可以帮助你的吗？"

        result = prompter.generate_prompt(instruction, label=label)

        self.assertTrue(result.endswith(label))

    def test_generate_prompt_with_all_params(self):
        """测试带所有参数的 generate_prompt"""
        prompter = Prompter(template_name="test_template")
        instruction = "计算"
        input_text = "1 + 1"
        label = "2"

        result = prompter.generate_prompt(instruction, input_text, label)

        self.assertIn("Instruction: 计算", result)
        self.assertIn("Input: 1 + 1", result)
        self.assertTrue(result.endswith("2"))

    def test_get_response(self):
        """测试 get_response 方法"""
        prompter = Prompter(template_name="test_template")
        output = "Instruction: 你好\nResponse: 你好！很高兴见到你。"

        response = prompter.get_response(output)

        self.assertEqual(response, "你好！很高兴见到你。")

    def test_get_response_with_multiline(self):
        """测试多行输出的 get_response"""
        prompter = Prompter(template_name="test_template")
        output = "Instruction: 介绍Python\nResponse: Python是一种编程语言。\n它简单易学。\n功能强大。"

        response = prompter.get_response(output)

        self.assertEqual(response, "Python是一种编程语言。\n它简单易学。\n功能强大。")

    def test_verbose_mode(self):
        """测试 verbose 模式"""
        # 创建一个 verbose 模式的 prompter，不应该报错
        prompter = Prompter(template_name="test_template", verbose=True)
        self.assertTrue(prompter._verbose)

    def test_template_structure(self):
        """测试模板结构完整性"""
        prompter = Prompter(template_name="test_template")

        # 检查必要的键是否存在
        required_keys = ["description", "prompt_input", "prompt_no_input", "response_split"]
        for key in required_keys:
            self.assertIn(key, prompter.template)

    def test_generate_prompt_consistency(self):
        """测试 generate_prompt 输出的一致性"""
        prompter = Prompter(template_name="test_template")
        instruction = "测试指令"

        result1 = prompter.generate_prompt(instruction)
        result2 = prompter.generate_prompt(instruction)

        self.assertEqual(result1, result2)


class TestPrompterFinancialTemplates(unittest.TestCase):
    """测试金融领域的模板"""

    def setUp(self):
        """设置测试环境，使用项目中的实际模板"""
        # 获取项目根目录
        self.project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.templates_dir = os.path.join(self.project_root, "templates")

    def test_alpaca_template_exists(self):
        """测试 alpaca 模板文件存在"""
        template_path = os.path.join(self.templates_dir, "alpaca.json")
        self.assertTrue(os.path.exists(template_path))

    def test_alpaca_template_structure(self):
        """测试 alpaca 模板结构"""
        template_path = os.path.join(self.templates_dir, "alpaca.json")
        with open(template_path, 'r', encoding='utf-8') as f:
            template = json.load(f)

        required_keys = ["description", "prompt_input", "prompt_no_input", "response_split"]
        for key in required_keys:
            self.assertIn(key, template)

    def test_fin_template_exists(self):
        """测试 fin_template 模板文件存在"""
        template_path = os.path.join(self.templates_dir, "fin_template.json")
        if os.path.exists(template_path):
            with open(template_path, 'r', encoding='utf-8') as f:
                template = json.load(f)

            required_keys = ["description", "prompt_input", "prompt_no_input", "response_split"]
            for key in required_keys:
                self.assertIn(key, template)
        else:
            self.skipTest("fin_template.json 不存在")


class TestPrompterEdgeCases(unittest.TestCase):
    """测试边界情况"""

    @classmethod
    def setUpClass(cls):
        """创建临时模板目录"""
        cls.temp_dir = tempfile.mkdtemp()
        cls.templates_dir = os.path.join(cls.temp_dir, "templates")
        os.makedirs(cls.templates_dir)

        # 创建测试模板
        cls.test_template = {
            "description": "Test template",
            "prompt_input": "Instruction: {instruction}\nInput: {input}\nResponse: ",
            "prompt_no_input": "Instruction: {instruction}\nResponse: ",
            "response_split": "Response:"
        }

        with open(os.path.join(cls.templates_dir, "edge_test.json"), 'w', encoding='utf-8') as f:
            json.dump(cls.test_template, f)

        cls.original_cwd = os.getcwd()
        os.chdir(cls.temp_dir)

    @classmethod
    def tearDownClass(cls):
        """清理"""
        os.chdir(cls.original_cwd)
        shutil.rmtree(cls.temp_dir)

    def test_empty_instruction(self):
        """测试空指令"""
        prompter = Prompter(template_name="edge_test")
        result = prompter.generate_prompt("")
        self.assertIn("Instruction:", result)

    def test_empty_input(self):
        """测试空 input 参数（应该走 no_input 分支）"""
        prompter = Prompter(template_name="edge_test")
        result = prompter.generate_prompt("指令", "")
        # 空字符串在布尔上下文中为 False，所以应该走 no_input 分支
        self.assertNotIn("Input:", result)

    def test_special_characters_in_instruction(self):
        """测试指令中包含特殊字符"""
        prompter = Prompter(template_name="edge_test")
        instruction = "你好！@#$%^&*()"
        result = prompter.generate_prompt(instruction)
        self.assertIn(instruction, result)

    def test_chinese_characters(self):
        """测试中文字符"""
        prompter = Prompter(template_name="edge_test")
        instruction = "股票和基金的区别是什么？"
        result = prompter.generate_prompt(instruction)
        self.assertIn(instruction, result)

    def test_long_instruction(self):
        """测试长指令"""
        prompter = Prompter(template_name="edge_test")
        instruction = "这是一个非常长的指令" * 100
        result = prompter.generate_prompt(instruction)
        self.assertIn(instruction, result)


if __name__ == "__main__":
    unittest.main(verbosity=2)
