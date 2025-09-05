import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import base64
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad, pad

class SimpleHollowKnightCryptoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("空洞骑士文本加密/解密工具")
        self.root.geometry("600x500")
        self.root.resizable(True, True)
        
        # AES Key
        self.key = b"UKu52ePUBwetZ9wNX88o54dnfKRu0T1l"
        
        # 创建主框架
        main_frame = ttk.Frame(root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 上方输入框 (用于加密或未加密的文本)
        ttk.Label(main_frame, text="输入文本:").pack(anchor=tk.W, pady=(0, 5))
        self.input_text = scrolledtext.ScrolledText(main_frame, height=10)
        self.input_text.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        # 加密和解密按钮
        ttk.Button(button_frame, text="↓ 加密 ↓", command=self.encrypt).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="↑ 解密 ↑", command=self.decrypt).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="清空两框", command=self.clear_all).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="交换内容", command=self.swap_content).pack(side=tk.RIGHT, padx=5)
        
        # 下方输入框 (用于加密或解密的结果)
        ttk.Label(main_frame, text="输出文本:").pack(anchor=tk.W, pady=(0, 5))
        self.output_text = scrolledtext.ScrolledText(main_frame, height=10)
        self.output_text.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 状态栏
        self.status_var = tk.StringVar()
        self.status_var.set("就绪")
        ttk.Label(root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W).pack(side=tk.BOTTOM, fill=tk.X)
    
    def encrypt(self):
        """加密上框的内容到下框"""
        content = self.input_text.get(1.0, tk.END).strip()
        if not content:
            messagebox.showwarning("警告", "请先输入需要加密的内容")
            return
            
        try:
            result = self.aes_encrypt(content)
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, result)
            self.status_var.set("加密成功")
        except Exception as e:
            messagebox.showerror("错误", f"加密失败: {str(e)}")
            self.status_var.set("加密失败")
    
    def decrypt(self):
        """解密上框的内容到下框"""
        content = self.input_text.get(1.0, tk.END).strip()
        if not content:
            messagebox.showwarning("警告", "请先输入需要解密的内容")
            return
            
        try:
            result = self.aes_decrypt(content)
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, result)
            self.status_var.set("解密成功")
        except Exception as e:
            messagebox.showerror("错误", f"解密失败: {str(e)}")
            self.status_var.set("解密失败")
    
    def clear_all(self):
        """清空两个输入框"""
        self.input_text.delete(1.0, tk.END)
        self.output_text.delete(1.0, tk.END)
        self.status_var.set("已清空")
        
    def swap_content(self):
        """交换两个输入框的内容"""
        input_content = self.input_text.get(1.0, tk.END)
        output_content = self.output_text.get(1.0, tk.END)
        
        self.input_text.delete(1.0, tk.END)
        self.output_text.delete(1.0, tk.END)
        
        self.input_text.insert(tk.END, output_content)
        self.output_text.insert(tk.END, input_content)
        
        self.status_var.set("内容已交换")
    
    def aes_decrypt(self, b64_data):
        """AES解密"""
        try:
            # Base64 解码
            cipher_bytes = base64.b64decode(b64_data)
            # 创建 AES-256-ECB 解密器
            cipher = AES.new(self.key, AES.MODE_ECB)

            # 解密
            decrypted_bytes = cipher.decrypt(cipher_bytes)
            decrypted_bytes = unpad(decrypted_bytes, AES.block_size)
            # 转换为字符串
            decrypted_text = decrypted_bytes.decode("utf-8")

            return decrypted_text

        except Exception as e:
            raise Exception(f"解密失败: {str(e)}")

    def aes_encrypt(self, plaintext):
        """AES加密"""
        try:
            # 将文本转换为字节并填充
            plaintext_bytes = plaintext.encode("utf-8")
            padded_data = pad(plaintext_bytes, AES.block_size)
            
            # 创建 AES-256-ECB 加密器
            cipher = AES.new(self.key, AES.MODE_ECB)

            # 加密
            encrypted_bytes = cipher.encrypt(padded_data)
            
            # 转换为 Base64 编码的字符串
            encrypted_b64 = base64.b64encode(encrypted_bytes).decode("utf-8")

            return encrypted_b64

        except Exception as e:
            raise Exception(f"加密失败: {str(e)}")

def main():
    root = tk.Tk()
    app = SimpleHollowKnightCryptoApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
