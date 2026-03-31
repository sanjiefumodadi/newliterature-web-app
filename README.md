# 学术文献引用网络分析

一个基于 Streamlit 和 PubMed API 的学术文献引用网络分析工具，用于可视化文献间的引用关系，识别核心文献，分类研究主题。

## 功能特点

- **文献检索**：通过关键词搜索 PubMed 文献
- **被引数获取**：正确获取文献的真实被引数
- **核心文献识别**：标记高被引文献为核心
- **研究主题分类**：自动分类并分配莫兰迪色系
- **引用网络可视化**：D3.js 力导向图交互式可视化
- **网络统计**：显示文献总数、引用关系、主题分布等

## 技术栈

- Python 3.8+
- Streamlit
- PubMed Entrez API
- D3.js
- lxml (XML 解析)
- requests (HTTP 请求)

## 本地运行步骤

1. **克隆仓库**
   ```bash
   git clone https://github.com/yourusername/newliterature-web-app.git
   cd newliterature-web-app
   ```

2. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **运行应用**
   ```bash
   streamlit run app.py
   ```

4. **使用说明**
   - 在左侧边栏输入搜索关键词
   - 设置最大文献数量
   - 输入邮箱地址（NCBI API 要求）
   - 点击"开始搜索"按钮
   - 查看文献列表和引用网络可视化

## 部署指南

### Streamlit Community Cloud 部署

1. **准备工作**
   - 确保所有文件已提交到 GitHub 仓库
   - 确保 `requirements.txt` 文件包含所有依赖
   - 确保 `.streamlit/config.toml` 文件配置正确

2. **部署步骤**
   - 访问 [Streamlit Community Cloud](https://share.streamlit.io/)
   - 点击"New app"
   - 选择你的 GitHub 仓库
   - 选择分支（通常是 main）
   - 输入主文件路径：`app.py`
   - 点击"Deploy"

3. **环境变量**
   - 无需额外环境变量，应用会使用用户输入的邮箱地址

## 测试关键词

以下关键词可用于测试应用功能：

1. **wheat genomic selection** - 小麦基因组选择
2. **machine learning in agriculture** - 农业中的机器学习
3. **CRISPR gene editing** - CRISPR 基因编辑

## 项目结构

```
newliterature-web-app/
├── app.py                # Streamlit 主应用
├── pubmed_api.py         # PubMed API 客户端
├── citation_network.py   # 引用网络分析
├── modules/
│   └── visualization.py  # D3.js 可视化
├── requirements.txt      # 依赖配置
├── .streamlit/
│   └── config.toml       # Streamlit 配置
├── .gitignore            # Git 忽略规则
└── README.md             # 项目说明
```

## 核心功能说明

### 1. PubMed API 客户端
- 搜索文献并获取 PMID
- 获取文献详情（标题、作者、年份、期刊、DOI）
- 正确获取被引数（解决旧应用 0 被引数问题）
- 获取文献间的引用关系

### 2. 引用网络分析
- 识别核心文献（被引数前30%或≥20）
- 基于关键词分类研究主题
- 分配莫兰迪色系
- 清洗网络数据（过滤无效引用、去重）

### 3. 可视化
- D3.js 力导向图
- 节点大小对应被引数
- 节点颜色对应研究主题
- 核心文献有黑色边框标记
- 交互功能（点击显示详情、缩放、拖拽）

## 注意事项

- 请遵守 NCBI API 使用规则，不要过于频繁地发送请求
- 由于 PubMed API 的限制，搜索结果可能会有一定延迟
- 被引数获取可能需要多次尝试，特别是对于高被引文献
- 建议使用有效的邮箱地址，以获得更高的 API 访问限额

## 许可证

MIT License
