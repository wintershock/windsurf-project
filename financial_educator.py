#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
金融教育模块入口文件
用于接收股票预测信息并生成金融教育内容
"""

import json
import sys
import os
import argparse
from typing import Dict, Any

# 导入百炼客户端
from modules import BailianClient
# 导入输入处理器
from input_processor import InputProcessor

# 全局配置
PROMPT_TEMPLATE_PATH = "prompt_template.txt"
FINANCIAL_CONCEPTS_PATH = "financial_concepts.json"
DEFAULT_TEST_FILE = "test_prediction.json"

# 使用环境变量或默认值获取API密钥
API_KEY = os.environ.get("BAILIAN_API_KEY", "sk-00c0fc19147d468cbb23f1c5ed46f0fb")

def load_prompt_template() -> str:
    """
    加载prompt模板
    
    Returns:
        str: prompt模板内容
    """
    try:
        with open(PROMPT_TEMPLATE_PATH, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"加载prompt模板失败: {e}")
        sys.exit(1)

def load_financial_concepts() -> Dict[str, Any]:
    """
    加载金融概念映射表
    
    Returns:
        Dict: 金融概念数据
    """
    try:
        with open(FINANCIAL_CONCEPTS_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"加载金融概念映射表失败: {e}")
        sys.exit(1)

def load_prediction_data(file_path: str) -> Dict[str, Any]:
    """
    加载股票预测数据
    
    Args:
        file_path: 预测数据文件路径
        
    Returns:
        Dict: 预测数据
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"加载预测数据失败: {e}")
        sys.exit(1)

def format_prediction_for_prompt(prediction_data: Dict[str, Any]) -> str:
    """
    将预测数据格式化为prompt的一部分
    
    Args:
        prediction_data: 预测数据
        
    Returns:
        str: 格式化后的预测数据文本
    """
    return json.dumps(prediction_data, ensure_ascii=False, indent=2)

def generate_financial_education(client: BailianClient, prediction_data: Dict[str, Any], 
                               prompt_template: str, concepts_data: Dict[str, Any]) -> str:
    """
    生成金融教育内容
    
    Args:
        client: 百炼客户端
        prediction_data: 预测数据
        prompt_template: 提示词模板
        concepts_data: 金融概念数据
        
    Returns:
        str: 生成的金融教育内容
    """
    # 初始化输入处理器
    processor = InputProcessor(FINANCIAL_CONCEPTS_PATH)
    
    # 处理输入数据
    processed_data = processor.process_input(prediction_data)
    
    # 获取需要解释的金融概念
    concepts_to_explain = processor.get_concepts_to_explain(processed_data)
    concept_info = "\n\n优先解释的金融概念\uff1a\n"
    for concept in concepts_to_explain:
        concept_info += f"- {concept['name']}\n"
    
    # 构建完整的提示词
    full_prompt = f"{prompt_template}\n\n以下是股票预测数据:\n{format_prediction_for_prompt(processed_data)}{concept_info}\n\n请根据上述数据生成金融教育内容。"
    
    # 调用百炼API
    result = client.call_qwen_plus(full_prompt)
    
    if result["success"]:
        print(f"生成成功！消耗tokens: {result['total_tokens']}, 响应时间: {result['response_time']:.2f}秒")
        return result["content"]
    else:
        print(f"生成失败: {result['error']}")
        return ""

def main():
    """主函数"""
    # 命令行参数解析
    parser = argparse.ArgumentParser(description='金融教育内容生成器')
    parser.add_argument('-f', '--file', type=str, default=DEFAULT_TEST_FILE,
                        help=f'预测数据文件路径 (默认: {DEFAULT_TEST_FILE})')
    parser.add_argument('-o', '--output', type=str, default=None,
                        help='输出文件路径 (默认: 输出到控制台)')
    parser.add_argument('-s', '--show-processed', action='store_true',
                        help='显示处理后的数据结构')
    args = parser.parse_args()
    
    # 加载必要数据
    prompt_template = load_prompt_template()
    concepts_data = load_financial_concepts()
    prediction_data = load_prediction_data(args.file)
    
    # 初始化输入处理器和百炼客户端
    processor = InputProcessor(FINANCIAL_CONCEPTS_PATH)
    client = BailianClient(API_KEY)
    
    # 处理输入数据
    processed_data = processor.process_input(prediction_data)
    
    # 显示处理后的数据（如果需要）
    if args.show_processed:
        print("\n===== 处理后的预测数据 =====\n")
        print(json.dumps(processed_data, ensure_ascii=False, indent=2))
        
        # 显示需要解释的概念
        concepts_to_explain = processor.get_concepts_to_explain(processed_data)
        print("\n===== 需要解释的金融概念 =====\n")
        for concept in concepts_to_explain:
            print(f"- {concept['name']}")
            if "definition" in concept:
                print(f"  定义: {concept['definition']}")
            if "analogy" in concept:
                print(f"  类比: {concept['analogy']}")
        print()
    
    # 生成金融教育内容
    education_content = generate_financial_education(client, prediction_data, prompt_template, concepts_data)
    
    # 输出结果
    if args.output:
        try:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(education_content)
            print(f"结果已保存到: {args.output}")
        except Exception as e:
            print(f"保存结果失败: {e}")
    else:
        print("\n===== 生成的金融教育内容 =====\n")
        print(education_content)

if __name__ == "__main__":
    main()
