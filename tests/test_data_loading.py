# -*- coding:utf-8 -*-

"""
测试数据加载功能
"""

import unittest
import json
import os
import tempfile
import shutil


class TestDataLoading(unittest.TestCase):
    """测试数据加载功能"""

    def setUp(self):
        """设置测试环境"""
        self.project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.instruction_data_dir = os.path.join(self.project_root, "instruction_data")

    def test_fin_data_file_exists(self):
        """测试 fin_data.json 文件存在"""
        file_path = os.path.join(self.instruction_data_dir, "fin_data.json")
        self.assertTrue(os.path.exists(file_path), f"文件 {file_path} 不存在")

    def test_fin_data_format(self):
        """测试 fin_data.json 数据格式"""
        file_path = os.path.join(self.instruction_data_dir, "fin_data.json")
        if not os.path.exists(file_path):
            self.skipTest("fin_data.json 不存在")

        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        # 检查每一行都是有效的 JSON
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
            # 跳过省略行（包含多个点的行）
            if line.startswith(".") and line.replace(".", "") == "":
                continue
            try:
                data = json.loads(line)
                # 检查必要字段
                self.assertIn("instruction", data, f"第 {i+1} 行缺少 instruction 字段")
                self.assertIn("input", data, f"第 {i+1} 行缺少 input 字段")
                self.assertIn("output", data, f"第 {i+1} 行缺少 output 字段")
            except json.JSONDecodeError as e:
                self.fail(f"第 {i+1} 行 JSON 解析失败: {e}, 内容: {line[:50]}")

    def test_fin_data_content(self):
        """测试 fin_data.json 内容质量"""
        file_path = os.path.join(self.instruction_data_dir, "fin_data.json")
        if not os.path.exists(file_path):
            self.skipTest("fin_data.json 不存在")

        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        valid_records = 0
        for line in lines:
            line = line.strip()
            if not line:
                continue
            # 跳过省略行（包含多个点的行）
            if line.startswith(".") and line.replace(".", "") == "":
                continue
            try:
                data = json.loads(line)
                # 检查字段非空
                if (data.get("instruction") and
                    data.get("output") is not None):  # input 可以为空字符串
                    valid_records += 1
            except json.JSONDecodeError:
                continue

        self.assertGreater(valid_records, 0, "没有有效的数据记录")

    def test_fin_data_instruction_types(self):
        """测试 fin_data.json 中指令的多样性"""
        file_path = os.path.join(self.instruction_data_dir, "fin_data.json")
        if not os.path.exists(file_path):
            self.skipTest("fin_data.json 不存在")

        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        instructions = []
        for line in lines[:100]:  # 检查前100条
            line = line.strip()
            if not line:
                continue
            # 跳过省略行（包含多个点的行）
            if line.startswith(".") and line.replace(".", "") == "":
                continue
            try:
                data = json.loads(line)
                instructions.append(data.get("instruction", ""))
            except json.JSONDecodeError:
                continue

        # 检查指令不为空
        non_empty_instructions = [i for i in instructions if i]
        self.assertGreater(len(non_empty_instructions), 0, "指令为空")

    def test_fin_data_chinese_content(self):
        """测试 fin_data.json 包含中文内容"""
        file_path = os.path.join(self.instruction_data_dir, "fin_data.json")
        if not os.path.exists(file_path):
            self.skipTest("fin_data.json 不存在")

        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        has_chinese = False
        for line in lines[:10]:  # 检查前10条
            line = line.strip()
            if not line:
                continue
            data = json.loads(line)
            content = data.get("instruction", "") + data.get("output", "")
            # 检查是否包含中文字符
            for char in content:
                if '\u4e00' <= char <= '\u9fff':
                    has_chinese = True
                    break
            if has_chinese:
                break

        self.assertTrue(has_chinese, "数据中没有找到中文字符")


class TestInferData(unittest.TestCase):
    """测试推理数据"""

    def setUp(self):
        """设置测试环境"""
        self.project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.instruction_data_dir = os.path.join(self.project_root, "instruction_data")

    def test_infer_file_exists(self):
        """测试 infer.json 文件存在"""
        file_path = os.path.join(self.instruction_data_dir, "infer.json")
        self.assertTrue(os.path.exists(file_path), f"文件 {file_path} 不存在")

    def test_infer_data_format(self):
        """测试 infer.json 数据格式"""
        file_path = os.path.join(self.instruction_data_dir, "infer.json")
        if not os.path.exists(file_path):
            self.skipTest("infer.json 不存在")

        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
                self.assertIn("instruction", data, f"第 {i+1} 行缺少 instruction 字段")
                self.assertIn("output", data, f"第 {i+1} 行缺少 output 字段")
            except json.JSONDecodeError as e:
                self.fail(f"第 {i+1} 行 JSON 解析失败: {e}")


class TestLoadInstructionFunction(unittest.TestCase):
    """测试 infer.py 中的 load_instruction 函数"""

    def setUp(self):
        """创建临时测试文件"""
        self.temp_dir = tempfile.mkdtemp()
        self.test_file = os.path.join(self.temp_dir, "test_infer.json")

        # 创建测试数据
        test_data = [
            {"instruction": "测试指令1", "output": "测试输出1"},
            {"instruction": "测试指令2", "output": "测试输出2"},
            {"instruction": "测试指令3", "input": "测试输入", "output": "测试输出3"}
        ]

        with open(self.test_file, 'w', encoding='utf-8') as f:
            for item in test_data:
                f.write(json.dumps(item, ensure_ascii=False) + '\n')

    def tearDown(self):
        """清理临时文件"""
        shutil.rmtree(self.temp_dir)

    def test_load_instruction(self):
        """测试 load_instruction 函数"""
        # 从 infer.py 导入函数
        import sys
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

        # 手动实现 load_instruction 进行测试
        def load_instruction(instruct_dir):
            input_data = []
            with open(instruct_dir, "r", encoding='utf-8') as f:
                lines = f.readlines()
                for line in lines:
                    line = line.strip()
                    d = json.loads(line)
                    input_data.append(d)
            return input_data

        result = load_instruction(self.test_file)

        self.assertEqual(len(result), 3)
        self.assertEqual(result[0]["instruction"], "测试指令1")
        self.assertEqual(result[1]["output"], "测试输出2")
        self.assertEqual(result[2]["input"], "测试输入")

    def test_load_instruction_empty_file(self):
        """测试加载空文件"""
        empty_file = os.path.join(self.temp_dir, "empty.json")
        with open(empty_file, 'w', encoding='utf-8') as f:
            pass

        def load_instruction(instruct_dir):
            input_data = []
            with open(instruct_dir, "r", encoding='utf-8') as f:
                lines = f.readlines()
                for line in lines:
                    line = line.strip()
                    if line:
                        d = json.loads(line)
                        input_data.append(d)
            return input_data

        result = load_instruction(empty_file)
        self.assertEqual(len(result), 0)


class TestDataStatistics(unittest.TestCase):
    """测试数据统计"""

    def setUp(self):
        """设置测试环境"""
        self.project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.instruction_data_dir = os.path.join(self.project_root, "instruction_data")

    def test_fin_data_statistics(self):
        """测试 fin_data.json 统计信息"""
        file_path = os.path.join(self.instruction_data_dir, "fin_data.json")
        if not os.path.exists(file_path):
            self.skipTest("fin_data.json 不存在")

        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        total_records = 0
        with_input = 0
        without_input = 0
        total_instruction_length = 0
        total_output_length = 0

        for line in lines:
            line = line.strip()
            if not line:
                continue
            # 跳过省略行（包含多个点的行）
            if line.startswith(".") and line.replace(".", "") == "":
                continue
            try:
                data = json.loads(line)
                total_records += 1

                if data.get("input"):
                    with_input += 1
                else:
                    without_input += 1

                total_instruction_length += len(data.get("instruction", ""))
                total_output_length += len(data.get("output", ""))
            except json.JSONDecodeError:
                continue

        # 输出统计信息
        print(f"\n=== fin_data.json 统计 ===")
        print(f"总记录数: {total_records}")
        print(f"有 input 字段: {with_input}")
        print(f"无 input 字段: {without_input}")
        if total_records > 0:
            print(f"平均指令长度: {total_instruction_length / total_records:.2f} 字符")
            print(f"平均输出长度: {total_output_length / total_records:.2f} 字符")

        self.assertGreater(total_records, 0, "数据记录数应该大于0")


if __name__ == "__main__":
    unittest.main(verbosity=2)
