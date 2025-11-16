from utils import *

import os
from glob import glob
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import CSVLoader, PyMuPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from chardet import detect
def doc2vec():
    # 定义文本分割器
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size = 300,
        chunk_overlap = 50
    )

    def _detect_encoding(p: str) -> str:
        # 读前 200KB 猜编码
        with open(p, 'rb') as f:
            raw = f.read(200_000)
        info = detect(raw) or {}
        enc = (info.get("encoding") or "").lower()
        # 常见修正：gb2312 -> gb18030 更稳；无编码则回退 utf-8
        if enc == "gb2312":
            enc = "gb18030"
        return enc or "utf-8"
    # 读取并分割文件
    dir_path = os.path.join(os.path.dirname(__file__), './data/inputs/')

    documents = []
    for file_path in glob(dir_path + '*.*'):
        loader = None
        lower = file_path.lower()

        if lower.endswith('.csv'):
            enc = _detect_encoding(file_path)
            # UTF-16/UTF-32 用统一名称“utf-16/utf-32”，Python 会根据 BOM 判大小端
            if enc.startswith("utf-16"):
                enc = "utf-16"
            elif enc.startswith("utf-32"):
                enc = "utf-32"
            try:
                loader = CSVLoader(file_path, encoding=enc)
                documents += loader.load_and_split(text_splitter)
            except UnicodeDecodeError:
                # 三级回退：utf-8-sig -> gb18030 -> gbk
                for enc2 in ("utf-8-sig", "gb18030", "gbk"):
                    try:
                        loader = CSVLoader(file_path, encoding=enc2)
                        documents += loader.load_and_split(text_splitter)
                        break
                    except UnicodeDecodeError:
                        continue

        elif lower.endswith('.pdf'):
            loader = PyMuPDFLoader(file_path)
            documents += loader.load_and_split(text_splitter)

        elif lower.endswith('.txt'):
            # 已安装 chardet，直接自动探测
            loader = TextLoader(file_path, autodetect_encoding=True)
            documents += loader.load_and_split(text_splitter)
    #print(documents)
            
    #向量化并存储
    if documents:
        vdb = Chroma.from_documents(
            documents = documents,
            embedding = get_embeddings_model(),
            persist_directory = os.path.join(os.path.dirname(__file__), './data/db/')
        )
        vdb.persist()


if __name__ == '__main__':
    doc2vec()