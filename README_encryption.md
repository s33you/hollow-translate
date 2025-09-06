# Hollow Knight 文本资源加密/解密工具使用说明

## 功能概述

这个工具支持对 Hollow Knight 游戏的文本资源进行加密和解密操作，现在支持：

- 命令行参数模式
- 交互式模式  
- 自定义源文件夹和输出文件夹
- 默认文件夹配置

## 使用方法

### 1. 交互式模式（推荐）

直接运行脚本，将启动交互式界面：

```bash
python aes_decrypter.py
```

或者明确指定交互模式：

```bash
python aes_decrypter.py -i
```

在交互模式中，你可以：
- 选择解密或加密操作
- 输入自定义的源文件夹和输出文件夹路径
- 使用默认路径（直接按回车）

### 2. 命令行模式

#### 解密操作

```bash
# 使用默认路径解密 (TextAsset -> Decrypted)
python aes_decrypter.py decrypt

# 指定自定义路径解密
python aes_decrypter.py decrypt -s "C:/path/to/source" -t "C:/path/to/output"

# 使用相对路径
python aes_decrypter.py decrypt -s "MyTextAssets" -t "MyDecrypted"
```

#### 加密操作

```bash
# 使用默认路径加密 (Translated -> Encrypted)
python aes_decrypter.py encrypt

# 指定自定义路径加密
python aes_decrypter.py encrypt -s "C:/path/to/source" -t "C:/path/to/output"

# 使用相对路径
python aes_decrypter.py encrypt -s "MyTranslated" -t "MyEncrypted"
```

### 3. 命令行参数说明

```bash
python aes_decrypter.py -h
```

参数说明：
- `operation`: 操作类型，可选值为 `decrypt`（解密）或 `encrypt`（加密）
- `-s, --source`: 源文件夹路径
- `-t, --target`: 输出文件夹路径  
- `-i, --interactive`: 启动交互式模式
- `-h, --help`: 显示帮助信息

## 默认文件夹配置

### 解密操作默认路径：
- 源文件夹: `TextAsset/`
- 输出文件夹: `Decrypted/`

### 加密操作默认路径：
- 源文件夹: `Translated/`
- 输出文件夹: `Encrypted/`

## 路径处理

- 支持绝对路径和相对路径
- 相对路径将基于脚本所在目录进行解析
- 如果源文件夹不存在，程序会提示是否创建
- 输出文件夹会自动创建（如果不存在）

## 使用示例

### 示例 1: 快速解密
```bash
python aes_decrypter.py decrypt
```

### 示例 2: 解密到自定义文件夹
```bash
python aes_decrypter.py decrypt -t "MyDecryptedFiles"
```

### 示例 3: 从自定义源文件夹加密
```bash
python aes_decrypter.py encrypt -s "MyTranslations" -t "MyEncryptedFiles"
```

### 示例 4: 交互式选择路径
```bash
python aes_decrypter.py -i
```

## 注意事项

1. 确保安装了所需的依赖包：`pycryptodome`
2. 源文件夹必须存在，否则程序会询问是否创建
3. 输出文件夹如果不存在会自动创建
4. 支持处理 `.txt` 和 `.xml` 文件
5. 解密时会将 `EN_` 前缀替换为 `ZH_`，并将 `.txt` 扩展名改为 `.xml`