import base64
import os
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


def process_text_assets():
    # 获取当前脚本所在目录
    base_path = Path(os.path.dirname(os.path.abspath(__file__)))
    
    # 源文件夹和目标文件夹
    source_dir = base_path / "TextAsset"
    target_dir = base_path / "Decrypted"
    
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
def process_encrypt_files():
    # 获取当前脚本所在目录
    base_path = Path(os.path.dirname(os.path.abspath(__file__)))
    
    # 源文件夹和目标文件夹
    source_dir = base_path / "Translated"
    target_dir = base_path / "Encrypted"
    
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

# 主程序
if __name__ == "__main__":
    print("Hollow Knight 文本资源处理工具")
    print("=" * 40)
    
    while True:
        print("\n请选择操作:")
        print("1. 解密TextAsset中的文件")
        print("2. 加密Translated中的文件")
        print("3. 退出")
        
        choice = input("\n请输入选项 (1-3): ")
        
        if choice == "1":
            process_text_assets()
        elif choice == "2":
            process_encrypt_files()
        elif choice == "3":
            print("\n感谢使用!")
            break
        else:
            print("\n无效选项，请重新选择")

