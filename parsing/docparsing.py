from llama_index.core import VectorStoreIndex, SimpleDirectoryReader
import nest_asyncio
from llama_cloud_services import LlamaParse
from pprint import pprint
from pathlib import Path
from typing import List, Tuple
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

nest_asyncio.apply()


def parse_documents(
    data_path="./data/medicine",
    api_key=None,
    result_type="markdown",
    num_workers=3,
    verbose=True,
    language="ch_sim"
):
    """
    解析指定目录下的PDF文档

    Args:
        data_path (str): 包含PDF文件的目录路径，默认为"./data"
        api_key (str): LlamaParse API密钥，如果为None则从环境变量LLAMAPARSE_API_KEY读取
        result_type (str): 解析结果类型，"markdown"或"text"，默认为"markdown"
        num_workers (int): 并行处理的worker数量，默认为3
        verbose (bool): 是否显示详细输出，默认为True
        language (str): 文档语言，默认为"ch_sim"

    Returns:
        List: 解析后的文档列表
    """
    # 如果没有提供API密钥，从环境变量获取
    if api_key is None:
        api_key = os.getenv('LLAMAPARSE_API_KEY')
        if not api_key:
            raise ValueError(
                "未提供LlamaParse API密钥。请通过以下方式之一提供：\n"
                "1. 在.env文件中设置 LLAMAPARSE_API_KEY=your_key\n"
                "2. 设置环境变量 LLAMAPARSE_API_KEY\n"
                "3. 调用函数时传入 api_key 参数"
            )

    parser = LlamaParse(
        api_key=api_key,
        result_type=result_type,
        num_workers=num_workers,
        verbose=verbose,
        language=language,
    )
    
    file_extractor = {".pdf": parser}
    documents_cloud = SimpleDirectoryReader(
        data_path, file_extractor=file_extractor
    ).load_data()
    
    return documents_cloud


def parse_single_file(
    file_path: str,
    api_key: str = None,
    result_type: str = "markdown",
    num_workers: int = 1,
    verbose: bool = True,
    language: str = "ch_sim"
) -> Tuple[str, str]:
    """
    解析单个PDF文件

    Args:
        file_path (str): PDF文件路径
        api_key (str): LlamaParse API密钥，如果为None则从环境变量LLAMAPARSE_API_KEY读取
        result_type (str): 解析结果类型，"markdown"或"text"，默认为"markdown"
        num_workers (int): 并行处理的worker数量，默认为1
        verbose (bool): 是否显示详细输出，默认为True
        language (str): 文档语言，默认为"ch_sim"

    Returns:
        Tuple[str, str]: (文件名, 解析后的内容)
    """
    # 如果没有提供API密钥，从环境变量获取
    if api_key is None:
        api_key = os.getenv('LLAMAPARSE_API_KEY')
        if not api_key:
            raise ValueError(
                "未提供LlamaParse API密钥。请在.env文件中设置 LLAMAPARSE_API_KEY=your_key"
            )
    try:
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        if file_path.suffix.lower() != '.pdf':
            raise ValueError(f"不支持的文件类型: {file_path.suffix}，仅支持PDF文件")
        
        # 创建临时目录
        temp_dir = file_path.parent / "temp_parse"
        temp_dir.mkdir(exist_ok=True)
        
        # 复制文件到临时目录
        temp_file = temp_dir / file_path.name
        import shutil
        shutil.copy2(file_path, temp_file)
        
        try:
            parser = LlamaParse(
                api_key=api_key,
                result_type=result_type,
                num_workers=num_workers,
                verbose=verbose,
                language=language,
            )
            
            file_extractor = {".pdf": parser}
            documents = SimpleDirectoryReader(
                str(temp_dir), file_extractor=file_extractor
            ).load_data()
            
            if documents:
                # 合并所有页面的内容（LlamaParse可能会将每页作为单独的document返回）
                content = "\n\n".join([doc.text for doc in documents])
                filename = file_path.name

                if verbose:
                    print(f"成功解析PDF文件: {filename}")
                    print(f"总页数: {len(documents)}")
                    print(f"内容长度: {len(content)} 字符")

                return filename, content
            else:
                raise ValueError("解析失败：未获取到文档内容")
                
        finally:
            # 清理临时文件
            if temp_file.exists():
                temp_file.unlink()
            if temp_dir.exists() and not any(temp_dir.iterdir()):
                temp_dir.rmdir()
                
    except Exception as e:
        print(f"解析PDF文件失败: {e}")
        raise


if __name__ == "__main__":
    # 示例用法
    documents = parse_documents()
    print(f"成功解析了 {len(documents)} 个文档")
    for doc in documents:
        pprint(doc.text)
        print("-"*100)