#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
空洞骑士翻译文件双语合并脚本

功能:
- 将英文原文 (Decrypted/) 和中文翻译 (Translated/) 合并
- 生成双语版本文件到 Bilingual/ 文件夹，格式为"中文&lt;br&gt;&lt;size=80%&gt;英文&lt;/size&gt;"
- 支持批量处理所有XML文件
- 保持原有XML格式和结构，正确处理XML转义
- 支持排除指定文件或文件模式

使用示例:
    # 合并所有文件（默认英文80%字体）
    python merge_bilingual.py

    # 合并单个文件
    python merge_bilingual.py --file ZH_Achievements.xml

    # 设置英文字体大小为70%
    python merge_bilingual.py --english-font-size 70%

    # 不使用小字体，英文和中文相同大小
    python merge_bilingual.py --english-font-size none

    # 排除特定文件
    python merge_bilingual.py --exclude "ZH_Credits*" --exclude "ZH_Test*"

    # 使用排除文件
    python merge_bilingual.py --exclude-file exclude.txt
"""

import os
import xml.etree.ElementTree as ET
from pathlib import Path
import argparse


class BilingualMerger:
    """双语文件合并器"""
    
    def __init__(self, english_dir="Decrypted", chinese_dir="Translated", output_dir="Bilingual", exclude_patterns=None, english_font_size="80%"):
        self.english_dir = Path(english_dir)
        self.chinese_dir = Path(chinese_dir)
        self.output_dir = Path(output_dir)
        self.exclude_patterns = exclude_patterns or []
        self.english_font_size = english_font_size
        
        # 确保输出目录存在
        self.output_dir.mkdir(exist_ok=True)
    
    def parse_xml_file(self, file_path):
        """解析XML文件并返回条目字典"""
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            entries = {}
            for entry in root.findall('entry'):
                name = entry.get('name')
                text = entry.text or ""
                if name:
                    entries[name] = text
            
            return entries
        except Exception as e:
            print(f"解析文件 {file_path} 时出错: {e}")
            return {}
    
    def create_bilingual_xml(self, english_entries, chinese_entries, output_path):
        """创建双语XML文件"""
        root = ET.Element("entries")
        
        # 获取所有条目名称（以英文为准）
        all_keys = set(english_entries.keys())
        
        for key in sorted(all_keys):
            entry = ET.SubElement(root, "entry")
            entry.set("name", key)
            
            # 获取英文和中文文本
            english_text = english_entries.get(key, "")
            chinese_text = chinese_entries.get(key, "")
            
            # 创建双语文本：中文<br><size=...>英文</size>
            if chinese_text and english_text:
                if chinese_text != english_text:  # 避免重复
                    if self.english_font_size and self.english_font_size.lower() != "none":
                        bilingual_text = f"{chinese_text}<br><size={self.english_font_size}>{english_text}</size>"
                    else:
                        bilingual_text = f"{chinese_text}<br>{english_text}"
                else:
                    bilingual_text = chinese_text
            elif chinese_text:
                bilingual_text = chinese_text
            elif english_text:
                bilingual_text = english_text
            else:
                bilingual_text = ""
            
            entry.text = bilingual_text
        
        # 格式化XML并写入文件
        self.format_and_save_xml(root, output_path)
    
    def escape_xml_attribute(self, text):
        """转义XML属性中的特殊字符"""
        return text.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;').replace('>', '&gt;')
    
    def escape_xml_content(self, text):
        """转义XML内容中的特殊字符（保留<br>和<size>标签）"""
        import re
        # 先保护HTML/Unity标签
        text = text.replace('<br>', '___BR_TAG___')
        # 保护size标签（支持各种size属性）
        text = re.sub(r'<size=([^>]+)>', r'___SIZE_OPEN_TAG_\1___', text)
        text = text.replace('</size>', '___SIZE_CLOSE_TAG___')
        # 转义其他特殊字符
        text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        # 恢复标签，但转义为实体
        text = text.replace('___BR_TAG___', '&lt;br&gt;')
        text = re.sub(r'___SIZE_OPEN_TAG_([^_]+)___', r'&lt;size=\1&gt;', text)
        text = text.replace('___SIZE_CLOSE_TAG___', '&lt;/size&gt;')
        return text
    
    def format_and_save_xml(self, root, output_path):
        """格式化XML并保存到文件"""
        # 手动构建XML字符串以避免过度转义
        xml_lines = ["<entries>"]
        
        for entry in root:
            name = self.escape_xml_attribute(entry.get('name', ''))
            text = self.escape_xml_content(entry.text or "")
            xml_lines.append(f'    <entry name="{name}">{text}</entry>')
        
        xml_lines.append("</entries>")
        
        # 写入文件
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(xml_lines))
    
    def indent_xml(self, elem, level=0):
        """为XML添加缩进格式"""
        i = "\n" + level * "    "
        if len(elem):
            if not elem.text or not elem.text.strip():
                elem.text = i + "    "
            if not elem.tail or not elem.tail.strip():
                elem.tail = i
            for child in elem:
                self.indent_xml(child, level + 1)
            if not child.tail or not child.tail.strip():
                child.tail = i
        else:
            if level and (not elem.tail or not elem.tail.strip()):
                elem.tail = i
    
    def merge_file(self, filename):
        """合并单个文件"""
        english_file = self.english_dir / filename
        chinese_file = self.chinese_dir / filename
        output_file = self.output_dir / filename
        
        if not english_file.exists():
            print(f"警告: 英文文件不存在: {english_file}")
            return False
        
        if not chinese_file.exists():
            print(f"警告: 中文文件不存在: {chinese_file}")
            return False
        
        print(f"正在合并: {filename}")
        
        # 解析文件
        english_entries = self.parse_xml_file(english_file)
        chinese_entries = self.parse_xml_file(chinese_file)
        
        if not english_entries and not chinese_entries:
            print(f"跳过空文件: {filename}")
            return False
        
        # 创建双语文件
        self.create_bilingual_xml(english_entries, chinese_entries, output_file)
        print(f"已生成双语文件: {output_file}")
        
        return True
    
    def should_exclude_file(self, filename):
        """检查文件是否应该被排除"""
        import fnmatch
        
        for pattern in self.exclude_patterns:
            if fnmatch.fnmatch(filename, pattern):
                return True
        return False
    
    def merge_all_files(self):
        """合并所有XML文件"""
        # 获取英文目录中的所有XML文件
        xml_files = list(self.english_dir.glob("*.xml"))
        
        if not xml_files:
            print("未找到XML文件")
            return
        
        # 过滤掉需要排除的文件，并记录被排除的文件
        filtered_files = []
        excluded_files = []
        
        for f in xml_files:
            if self.should_exclude_file(f.name):
                excluded_files.append(f.name)
            else:
                filtered_files.append(f)
        
        if excluded_files:
            print(f"排除了 {len(excluded_files)} 个文件:")
            for filename in excluded_files:
                print(f"  - {filename}")
            print()
        
        if not filtered_files:
            print("所有文件都被排除了")
            return
        
        print(f"找到 {len(filtered_files)} 个XML文件需要处理")
        print("-" * 50)
        
        success_count = 0
        for xml_file in filtered_files:
            filename = xml_file.name
            if self.merge_file(filename):
                success_count += 1
        
        print("-" * 50)
        print(f"合并完成! 成功处理 {success_count}/{len(filtered_files)} 个文件")
        print(f"双语文件已保存到: {self.output_dir.absolute()}")


def main():
    parser = argparse.ArgumentParser(description='合并空洞骑士翻译文件为双语版本')
    parser.add_argument('--english-dir', default='Decrypted', help='英文文件目录 (默认: Decrypted)')
    parser.add_argument('--chinese-dir', default='Translated', help='中文文件目录 (默认: Translated)')
    parser.add_argument('--output-dir', default='Bilingual', help='输出目录 (默认: Bilingual)')
    parser.add_argument('--file', help='指定单个文件名进行合并')
    parser.add_argument('--exclude', action='append', help='排除文件的模式 (支持通配符), 可多次使用')
    parser.add_argument('--exclude-file', help='包含排除模式的文件，每行一个模式')
    parser.add_argument('--english-font-size', default='80%', help='英文字体大小 (默认: 80%%, 使用"none"表示不使用小字体)')
    
    args = parser.parse_args()
    
    # 处理排除模式
    exclude_patterns = []
    if args.exclude:
        exclude_patterns.extend(args.exclude)
    
    if args.exclude_file:
        try:
            with open(args.exclude_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):  # 忽略空行和注释
                        exclude_patterns.append(line)
        except FileNotFoundError:
            print(f"警告: 排除文件不存在: {args.exclude_file}")
        except Exception as e:
            print(f"读取排除文件时出错: {e}")
    
    merger = BilingualMerger(args.english_dir, args.chinese_dir, args.output_dir, exclude_patterns, args.english_font_size)
    
    if args.file:
        # 合并单个文件
        if merger.should_exclude_file(args.file):
            print(f"文件 {args.file} 被排除，跳过处理")
        else:
            merger.merge_file(args.file)
    else:
        # 合并所有文件
        merger.merge_all_files()


if __name__ == "__main__":
    main()