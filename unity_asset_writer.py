import os
import sys
from pathlib import Path

# Check if UnityPy is installed, if not, install it
try:
    import UnityPy
except ImportError:
    print("安装 UnityPy 中...")
    import subprocess

    subprocess.check_call([sys.executable, "-m", "pip", "install", "UnityPy"])
    import UnityPy

    print("UnityPy 已成功安装")


def write_to_resources_assets(encrypted_dir, resources_assets_path):
    """
    将加密文本内容写入Unity resources.assets文件中对应的TextAsset对象

    参数:
    encrypted_dir -- 加密文件所在目录的路径
    resources_assets_path -- Unity resources.assets文件的路径
    """
    print("Hollow Knight 资源文件写入工具")
    print("=" * 40)

    # 检查文件和目录是否存在
    encrypted_dir_path = Path(encrypted_dir)
    resources_path = Path(resources_assets_path)

    if not encrypted_dir_path.exists():
        print(f"错误: 加密文件目录 '{encrypted_dir}' 不存在")
        return False

    if not resources_path.exists():
        print(f"错误: resources.assets 文件 '{resources_assets_path}' 不存在")
        return False

    # 获取所有加密文件
    encrypted_files = list(encrypted_dir_path.glob("*.txt"))
    total_files = len(encrypted_files)

    if total_files == 0:
        print(f"没有找到加密文件在 '{encrypted_dir}'")
        return False

    print(f"找到 {total_files} 个加密文件")
    print("=" * 40)

    # 加载Unity资源文件
    try:
        print(f"正在加载资源文件: {resources_assets_path}")
        env = UnityPy.load(resources_assets_path)

        # 创建文件名到内容的映射
        encrypted_content_map = {}

        # 读取所有加密文件的内容
        for file_path in encrypted_files:
            file_name = file_path.stem  # 不包括扩展名的文件名

            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                encrypted_content_map[file_name] = content
                print(f"已读取: {file_name}")
            except Exception as e:
                print(f"读取文件 {file_path} 失败: {str(e)}")

        # 跟踪已更新的文件
        updated_files = []
        not_found_files = []

        # 遍历所有资源对象
        for obj in env.objects:
            # 处理字体
            if obj.type.name == "Font":
                data = obj.read()

                # 修改字体设置
                data.m_FontNames = ['Microsoft YaHei']
                data.m_FontData = b''
                data.m_Name='Microsoft YaHei'
                data.save()
                continue
            # 只处理TextAsset对象
            if obj.type.name == "TextAsset":
                # 获取对象的路径ID和名称
                data = obj.read()

                # 获取资源的名称 (TextAsset可能通过不同方式访问名称)
                resource_name = None
                if hasattr(data, "name") and data.name is not None:
                    resource_name = data.name
                elif hasattr(obj, "name") and obj.name is not None:
                    resource_name = obj.name
                elif hasattr(data, "m_Name") and data.m_Name is not None:
                    resource_name = data.m_Name
                elif hasattr(obj, "container"):
                    # 尝试从容器中获取名称
                    try:
                        if (
                            obj.container
                            and len(obj.container) > 0
                            and obj.container[0] is not None
                        ):
                            resource_name = obj.container[0]
                    except (IndexError, AttributeError):
                        pass

                # 如果无法获取名称，跳过此对象
                if resource_name is None:
                    continue

                # 调试输出
                print(f"找到TextAsset对象: {resource_name}")

                # 如果资源名称在我们的加密文件列表中
                for file_name in encrypted_content_map:
                    # 找到匹配的资源
                    if resource_name == file_name:
                        print(f"更新资源: {resource_name} (使用文件 {file_name})")
                        # 更新TextAsset的内容
                        data.m_Script = encrypted_content_map[file_name]
                        data.save()
                        updated_files.append(file_name)
                        break

        # 检查是否有未找到的文件
        for file_name in encrypted_content_map:
            if file_name not in updated_files:
                not_found_files.append(file_name)

        # 如果有未找到的文件，提示用户
        if not_found_files:
            print("\n警告: 以下文件没有找到对应的资源:")
            for file_name in not_found_files:
                print(f"  - {file_name}")

        # 保存修改后的资源文件
        if updated_files:
            backup_path = str(resources_path) + ".backup"
            print(f"\n创建备份: {backup_path}")
            # 创建原始文件的备份
            with open(resources_path, "rb") as f_in:
                with open(backup_path, "wb") as f_out:
                    f_out.write(f_in.read())

            print(f"保存修改后的资源文件: {resources_path}")

            # 获取原始文件大小
            original_size = os.path.getsize(backup_path)

            # 使用packer='original'参数保留全部资源内容
            data_to_save = env.file.save(packer="original")

            # 检查生成的数据大小
            new_size = len(data_to_save)
            size_ratio = new_size / original_size if original_size > 0 else 0

            # 如果大小差异过大（小于原文件的80%或大于120%），发出警告
            if size_ratio < 0.8 or size_ratio > 1.2:
                print(f"\n警告: 修改后的文件大小与原文件差异较大")
                print(f"原始文件大小: {original_size / 1024:.2f} KB")
                print(f"新文件大小: {new_size / 1024:.2f} KB")
                print(f"大小比例: {size_ratio:.2f}")

                # 提示用户确认是否继续
                confirm = input("\n文件大小变化显著，是否仍要保存? (y/n): ")
                if confirm.lower() != "y":
                    print("取消保存操作")
                    return False

            # 写入修改后的数据
            with open(resources_path, "wb") as f:
                f.write(data_to_save)

            print(f"\n成功更新 {len(updated_files)} 个资源")
            print(f"原始文件大小: {original_size / 1024:.2f} KB")
            print(f"新文件大小: {new_size / 1024:.2f} KB")
            return True
        else:
            print("\n没有找到任何匹配的资源可以更新")
            return False

    except Exception as e:
        print(f"处理资源文件时发生错误: {str(e)}")
        import traceback

        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("Unity资源文件写入工具")
    print("=" * 40)

    # 获取当前脚本所在目录
    base_path = Path(os.path.dirname(os.path.abspath(__file__)))
    encrypted_dir = base_path / "Encrypted"

    # 询问用户resources.assets文件路径
    print("\n请输入resources.assets文件的路径:")
    print(
        "例如: D:/Steam/steamapps/common/Hollow Knight/hollow_knight_Data/resources.assets"
    )
    resources_assets_path = input("> ")

    if not resources_assets_path:
        print("未提供有效路径，退出程序")
        sys.exit(1)

    # 执行写入操作
    success = write_to_resources_assets(encrypted_dir, resources_assets_path)

    if success:
        print("\n操作完成! 资源文件已更新。")
    else:
        print("\n操作失败! 请检查错误信息。")
