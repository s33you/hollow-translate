import os
import time
from openai import OpenAI
from pathlib import Path
from tqdm import tqdm

# OpenAI API配置
# 请在此处设置您的API密钥
OPENAI_API_KEY = ""  # 替换为您的实际API密钥

# 设置OpenAI客户端
client = None


# 设置API密钥
def setup_openai():
    """设置OpenAI API密钥"""
    global client

    base_url = "https://api.gpt.ge/v1/"

    if not OPENAI_API_KEY:
        api_key = input("请输入您的OpenAI API密钥: ").strip()
        if not api_key:
            print("错误: API密钥不能为空!")
            return False
        client = OpenAI(api_key=api_key, base_url=base_url)
    else:
        client = OpenAI(api_key=OPENAI_API_KEY, base_url=base_url)
    return True


# 翻译文本
def translate_text(text, source_lang="en", target_lang="zh-CN"):
    """使用OpenAI API翻译文本"""
    global client
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": f"您是一位专业的游戏文本翻译专家，精通{source_lang}和{target_lang}。请将以下游戏文本翻译成{target_lang},该游戏是一款银河恶魔城游戏，保持游戏术语的准确性和原文的风格。并且保持原来的文本结构不要破坏它",
                },
                {
                    "role": "user",
                    "content": f"翻译以下文本从{source_lang}到{target_lang}:\n\n{text}",
                },
            ],
            temperature=0.3,  # 降低温度以获得更一致的翻译
        )

        translated_text = response.choices[0].message.content.strip()
        return translated_text

    except Exception as e:
        print(f"翻译API调用失败: {str(e)}")
        return None


# 处理文本文件翻译
def process_translation():
    """处理解密文件的翻译"""
    # 获取当前脚本所在目录
    base_path = Path(os.path.dirname(os.path.abspath(__file__)))

    # 源文件夹和目标文件夹
    source_dir = base_path / "Decrypted"
    target_dir = base_path / "Translated"

    # 检查源目录是否存在
    if not source_dir.exists():
        print(f"错误: 源目录 {source_dir} 不存在!")
        print("请先运行解密程序生成解密文件。")
        return

    # 创建输出目录（如果不存在）
    if not target_dir.exists():
        target_dir.mkdir(parents=True)
        print(f"已创建输出目录: {target_dir}")

    # 获取所有.txt和.xml文件
    txt_files = list(source_dir.glob("*.txt"))
    xml_files = list(source_dir.glob("*.xml"))
    all_files = txt_files + xml_files
    total_files = len(all_files)

    if total_files == 0:
        print("没有找到需要翻译的文件!")
        return

    print(f"找到 {total_files} 个文本文件需要翻译")
    print("=" * 40)

    # 选择语言
    print("\n请选择翻译方向:")
    print("1. 英文 -> 中文")
    print("2. 中文 -> 英文")
    direction = input("\n请输入选项 (1-2): ")

    if direction == "1":
        source_lang = "en"
        target_lang = "zh-CN"
        print("\n已选择: 英文 -> 中文")
    elif direction == "2":
        source_lang = "zh-CN"
        target_lang = "en"
        print("\n已选择: 中文 -> 英文")
    else:
        print("\n无效选项，默认使用 英文 -> 中文")
        source_lang = "en"
        target_lang = "zh-CN"

    # 处理每个文件
    for i, file_path in enumerate(tqdm(all_files), 1):
        file_name = file_path.name
        output_path = target_dir / file_name
        is_xml = file_path.suffix.lower() == ".xml"

        try:
            print(f"[{i}/{total_files}] 正在处理: {file_name}")

            # 读取文件
            with open(file_path, "r", encoding="utf-8") as f:
                original_content = f.read().strip()

            # 检查文件大小
            if len(original_content) > 10000:
                print(
                    f"  警告: 文件 {file_name} 内容过长 ({len(original_content)} 字符)，将分段翻译"
                )

                # 分段处理，使用不同的分割逻辑
                segments = split_content(original_content, max_length=4000, is_xml=is_xml)
                translated_segments = []

                for j, segment in enumerate(segments, 1):
                    print(f"  翻译片段 {j}/{len(segments)}...")
                    translated_segment = translate_text(
                        segment, source_lang, target_lang
                    )

                    if translated_segment:
                        translated_segments.append(translated_segment)
                    else:
                        print(f"  片段 {j} 翻译失败，使用原文")
                        translated_segments.append(segment)

                    # 避免API限流
                    time.sleep(1)

                # 合并翻译结果
                if is_xml:
                    # 对于XML文件，需要特殊处理
                    import re
                    root_tag = re.search(r'<([^/>]+?)>', original_content)
                    if root_tag:
                        root_tag = root_tag.group(1)
                        # 去掉每个段的XML根标签，然后合并内容
                        clean_segments = []
                        for seg in translated_segments:
                            # 去除段编根标签
                            clean_seg = re.sub(f'^<{root_tag}>|</{root_tag}>$', '', seg.strip())
                            clean_segments.append(clean_seg)
                        
                        # 格式化XML内容
                        formatted_content = format_xml_content(''.join(clean_segments))
                        
                        # 用单个根标签包裹合并的内容
                        translated_content = f"<{root_tag}>\n{formatted_content}\n</{root_tag}>"
                    else:
                        # 如果没有找到根标签，直接合并
                        translated_content = "".join(translated_segments)
                else:
                    # 非XML文件正常合并
                    translated_content = "\n\n".join(translated_segments)

            else:
                # 直接翻译整个文件
                translated_content = translate_text(
                    original_content, source_lang, target_lang
                )

                if not translated_content:
                    print(f"  翻译失败，保存原文")
                    translated_content = original_content

            # 保存翻译内容
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(translated_content)

            print(f"  成功翻译并保存到: {output_path}")

            # 避免API限流
            time.sleep(1)

        except Exception as e:
            print(f"  处理文件 {file_name} 失败: {str(e)}")

    print("\n翻译完成!")
    print(f"翻译后的文件已保存到: {target_dir}")


# 分割内容为较小的片段
def split_content(content, max_length=4000, is_xml=False):
    """将内容分割为较小的片段，避免超过API限制"""
    # 如果是XML文件，使用专门的XML分割函数
    if is_xml:
        return split_xml_content(content, max_length)
    
    # 非XML文件的原有分割逻辑
    # 首先尝试按段落分割
    paragraphs = content.split("\n\n")
    segments = []
    current_segment = ""

    for para in paragraphs:
        # 如果段落本身超过最大长度，需要进一步分割
        if len(para) > max_length:
            # 如果当前段落不为空，先保存
            if current_segment:
                segments.append(current_segment)
                current_segment = ""

            # 按句子分割长段落
            sentences = (
                para.replace(". ", ".\n")
                .replace("! ", "!\n")
                .replace("? ", "?\n")
                .split("\n")
            )

            for sentence in sentences:
                if len(sentence) > max_length:
                    # 如果单个句子仍然过长，按字符分割
                    for i in range(0, len(sentence), max_length):
                        segments.append(sentence[i : i + max_length])
                else:
                    if len(current_segment) + len(sentence) + 1 > max_length:
                        segments.append(current_segment)
                        current_segment = sentence
                    else:
                        if current_segment:
                            current_segment += " " + sentence
                        else:
                            current_segment = sentence
        else:
            # 检查添加这个段落后是否会超过最大长度
            if len(current_segment) + len(para) + 2 > max_length:
                segments.append(current_segment)
                current_segment = para
            else:
                if current_segment:
                    current_segment += "\n\n" + para
                else:
                    current_segment = para

    # 添加最后一个段落
    if current_segment:
        segments.append(current_segment)

    return segments


# 专门用于XML内容的分割函数
def split_xml_content(content, max_length=4000):
    """将XML内容分割为较小的片段，保持每个entry标签的完整性"""
    import re
    
    # 提取XML根标签，通常是<entries>开始和</entries>结束
    root_start_match = re.search(r'<([^/>]+?)>', content)
    root_end_match = re.search(r'</([^>]+?)>\s*$', content)
    
    root_tag = ""
    if root_start_match and root_end_match and root_start_match.group(1) == root_end_match.group(1):
        root_tag = root_start_match.group(1)
    
    # 使用正则表达式提取所有<entry>元素
    entry_pattern = r'<entry[^>]*>[^<]*</entry>'
    entries = re.findall(entry_pattern, content)
    
    if not entries:
        # 如果没有找到entry标签，退回到普通分割逻辑
        return split_content(content, max_length, is_xml=False)
    
    # 分组entry到适当大小的块中
    segments = []
    current_segment = f"<{root_tag}>" if root_tag else ""
    current_length = len(current_segment)
    
    for entry in entries:
        # 计算添加这个entry后的长度
        entry_length = len(entry)
        
        if current_length + entry_length + 10 > max_length and current_length > len(f"<{root_tag}>"):
            # 如果添加这个entry会超过最大长度，完成当前段落
            if root_tag:
                current_segment += f"</{root_tag}>"
            segments.append(current_segment)
            current_segment = f"<{root_tag}>" if root_tag else ""
            current_length = len(current_segment)
        
        # 添加entry到当前段落
        current_segment += entry
        current_length += entry_length
    
    # 添加最后一个段落
    if current_length > len(f"<{root_tag}>"):
        if root_tag:
            current_segment += f"</{root_tag}>"
        segments.append(current_segment)
    
    return segments


# 格式化XML内容
def format_xml_content(content):
    """格式化XML内容，使每个entry标签有适当的缩进"""
    import re
    
    # 查找所有entry标签
    entries = re.findall(r'(<entry[^>]*>.*?</entry>)', content, re.DOTALL)
    if not entries:
        return content
    
    # 格式化每个entry
    formatted_entries = []
    for entry in entries:
        # 检测entry是否跨越多行
        if "\n" in entry:
            # 为多行entry添加缩进
            lines = entry.split("\n")
            indented_lines = [lines[0]] # 第一行不缩进
            for line in lines[1:-1]:
                if line.strip():
                    indented_lines.append("    " + line)
            if len(lines) > 1:
                indented_lines.append(lines[-1])
            formatted_entry = "\n".join(indented_lines)
        else:
            formatted_entry = entry
        formatted_entries.append("    " + formatted_entry)
    
    # 返回格式化后的内容
    return "\n".join(formatted_entries)

# 主程序
if __name__ == "__main__":
    print("OpenAI 文本翻译工具")
    print("=" * 40)

    # 设置OpenAI API
    if not setup_openai():
        exit(1)

    process_translation()

    print("\n感谢使用!")
