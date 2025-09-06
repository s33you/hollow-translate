import base64
import os
import argparse
from pathlib import Path
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad, pad


def aes_decrypt(b64_data):
    try:
        # AES Key (32 bytes for AES-256)
        key = b"UKu52ePUBwetZ9wNX88o54dnfKRu0T1l"

        # Base64 解码
        cipher_bytes = base64.b64decode(b64_data)
        # 创建 AES-256-ECB 解密器
        cipher = AES.new(key, AES.MODE_ECB)

        # 解密
        decrypted_bytes = cipher.decrypt(cipher_bytes)
        decrypted_bytes = unpad(decrypted_bytes, AES.block_size)
        # 转换为字符串
        decrypted_text = decrypted_bytes.decode("utf-8")

        return decrypted_text

    except Exception as e:
        return f"解密失败: {str(e)}"


def process_text_assets(source_dir=None, target_dir=None):
    # 获取当前脚本所在目录
    base_path = Path(os.path.dirname(os.path.abspath(__file__)))
    
    # 默认文件夹配置
    DEFAULT_DECRYPT_SOURCE = "TextAsset"
    DEFAULT_DECRYPT_TARGET = "Decrypted"
    
    # 如果没有指定路径，使用默认路径或询问用户
    if source_dir is None:
        source_dir = base_path / DEFAULT_DECRYPT_SOURCE
    else:
        source_dir = Path(source_dir)
        
    if target_dir is None:
        target_dir = base_path / DEFAULT_DECRYPT_TARGET
    else:
        target_dir = Path(target_dir)
    
    # 创建输出目录（如果不存在）
    if not target_dir.exists():
        target_dir.mkdir(parents=True)
    
    # 获取所有.txt文件
    txt_files = list(source_dir.glob("*.txt"))
    total_files = len(txt_files)
    
    print(f"找到 {total_files} 个文本文件需要解密")
    print("=" * 40)
    
    # 处理每个文件
    for i, file_path in enumerate(txt_files, 1):
        file_name = file_path.name
        output_path = target_dir / file_name.replace(".txt", ".xml").replace("EN_", "ZH_")
        
        try:
            print(f"[{i}/{total_files}] 正在处理: {file_name}")
            
            # 读取加密文件
            with open(file_path, "r", encoding="utf-8") as f:
                encrypted_data = f.read().strip()
            
            # 解密内容
            decrypted_content = aes_decrypt(encrypted_data)
            
            # 保存解密内容
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(decrypted_content)
                
            print(f"  成功解密并保存到: {output_path}")
            
        except Exception as e:
            print(f"  处理文件 {file_name} 失败: {str(e)}")
    
    print("\n解密完成!")
    print(f"解密后的文件已保存到: {target_dir}")

def aes_encrypt(plaintext):
    try:
        # AES Key (32 bytes for AES-256)
        key = b"UKu52ePUBwetZ9wNX88o54dnfKRu0T1l"

        # 将文本转换为字节并填充
        plaintext_bytes = plaintext.encode("utf-8")
        padded_data = pad(plaintext_bytes, AES.block_size)
        
        # 创建 AES-256-ECB 加密器
        cipher = AES.new(key, AES.MODE_ECB)

        # 加密
        encrypted_bytes = cipher.encrypt(padded_data)
        
        # 转换为 Base64 编码的字符串
        encrypted_b64 = base64.b64encode(encrypted_bytes).decode("utf-8")

        return encrypted_b64

    except Exception as e:
        return f"加密失败: {str(e)}"
def process_encrypt_files(source_dir=None, target_dir=None):
    # 获取当前脚本所在目录
    base_path = Path(os.path.dirname(os.path.abspath(__file__)))
    
    # 默认文件夹配置
    DEFAULT_ENCRYPT_SOURCE = "Translated"
    DEFAULT_ENCRYPT_TARGET = "Encrypted"
    
    # 如果没有指定路径，使用默认路径或询问用户
    if source_dir is None:
        source_dir = base_path / DEFAULT_ENCRYPT_SOURCE
    else:
        source_dir = Path(source_dir)
        
    if target_dir is None:
        target_dir = base_path / DEFAULT_ENCRYPT_TARGET
    else:
        target_dir = Path(target_dir)
    
    # 创建输出目录（如果不存在）
    if not target_dir.exists():
        target_dir.mkdir(parents=True)
    
    # 获取所有.txt和.xml文件
    files = list(source_dir.glob("*.txt")) + list(source_dir.glob("*.xml"))
    total_files = len(files)
    
    print(f"找到 {total_files} 个文件需要加密")
    print("=" * 40)
    
    # 处理每个文件
    for i, file_path in enumerate(files, 1):
        file_name = file_path.name
        output_path = target_dir / file_name.replace('.xml', '.txt')
        
        try:
            print(f"[{i}/{total_files}] 正在处理: {file_name}")
            
            # 读取明文文件
            with open(file_path, "r", encoding="utf-8") as f:
                plaintext = f.read()
            
            # 加密内容
            encrypted_content = aes_encrypt(plaintext)
            
            # 保存加密内容
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(encrypted_content)
                
            print(f"  成功加密并保存到: {output_path}")
            
        except Exception as e:
            print(f"  处理文件 {file_name} 失败: {str(e)}")
    
    print("\n加密完成!")
    print(f"加密后的文件已保存到: {target_dir}")


def get_user_input_paths(operation_type):
    """获取用户输入的路径"""
    base_path = Path(os.path.dirname(os.path.abspath(__file__)))
    
    if operation_type == "decrypt":
        default_source = base_path / "TextAsset"
        default_target = base_path / "Decrypted"
        print(f"\n默认源文件夹: {default_source}")
        print(f"默认输出文件夹: {default_target}")
    else:  # encrypt
        default_source = base_path / "Translated"
        default_target = base_path / "Encrypted"
        print(f"\n默认源文件夹: {default_source}")
        print(f"默认输出文件夹: {default_target}")
    
    print("\n按回车键使用默认路径，或输入自定义路径:")
    
    # 获取源文件夹路径
    source_input = input(f"源文件夹路径 (默认: {default_source.name}): ").strip()
    if source_input:
        source_dir = Path(source_input)
        if not source_dir.is_absolute():
            source_dir = base_path / source_input
    else:
        source_dir = default_source
    
    # 获取输出文件夹路径
    target_input = input(f"输出文件夹路径 (默认: {default_target.name}): ").strip()
    if target_input:
        target_dir = Path(target_input)
        if not target_dir.is_absolute():
            target_dir = base_path / target_input
    else:
        target_dir = default_target
    
    # 验证源文件夹是否存在
    if not source_dir.exists():
        print(f"\n警告: 源文件夹不存在: {source_dir}")
        create = input("是否创建该文件夹? (y/n): ").strip().lower()
        if create == 'y':
            source_dir.mkdir(parents=True, exist_ok=True)
            print(f"已创建文件夹: {source_dir}")
        else:
            print("操作已取消")
            return None, None
    
    return str(source_dir), str(target_dir)


def interactive_mode():
    """交互式模式"""
    print("Hollow Knight 文本资源处理工具")
    print("=" * 40)
    
    while True:
        print("\n请选择操作:")
        print("1. 解密文件 (TextAsset -> Decrypted)")
        print("2. 加密文件 (Translated -> Encrypted)")
        print("3. 退出")
        
        choice = input("\n请输入选项 (1-3): ").strip()
        
        if choice == "1":
            paths = get_user_input_paths("decrypt")
            if paths[0] and paths[1]:
                process_text_assets(paths[0], paths[1])
        elif choice == "2":
            paths = get_user_input_paths("encrypt")
            if paths[0] and paths[1]:
                process_encrypt_files(paths[0], paths[1])
        elif choice == "3":
            print("\n感谢使用!")
            break
        else:
            print("\n无效选项，请重新选择")


def main():
    parser = argparse.ArgumentParser(description='Hollow Knight 文本资源加密/解密工具')
    parser.add_argument('operation', nargs='?', choices=['decrypt', 'encrypt'], 
                       help='操作类型: decrypt(解密) 或 encrypt(加密)')
    parser.add_argument('-s', '--source', help='源文件夹路径')
    parser.add_argument('-t', '--target', help='输出文件夹路径')
    parser.add_argument('-i', '--interactive', action='store_true', 
                       help='启动交互式模式')
    
    args = parser.parse_args()
    
    # 如果没有参数或指定了交互模式，启动交互式界面
    if not args.operation or args.interactive:
        interactive_mode()
        return
    
    # 命令行模式
    if args.operation == 'decrypt':
        print("开始解密操作...")
        process_text_assets(args.source, args.target)
    elif args.operation == 'encrypt':
        print("开始加密操作...")
        process_encrypt_files(args.source, args.target)


# 主程序
if __name__ == "__main__":
    main()

