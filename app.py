import streamlit as st
import time
from pubmed_api import PubMedAPIClient
from citation_network import CitationNetworkAnalyzer
from modules.visualization import generate_d3_visualization

# 设置页面配置
st.set_page_config(
    page_title="学术文献引用网络分析",
    page_icon="📚",
    layout="wide"
)

# 初始化分析器
analyzer = CitationNetworkAnalyzer()

# 主界面布局
st.title("学术文献引用网络分析")

# 左侧检索设置
with st.sidebar:
    st.header("检索设置")
    search_keyword = st.text_input("输入搜索关键词", placeholder="例如: genomic selection breeding")
    max_papers = st.slider("最大文献数量", min_value=5, max_value=50, value=20, step=1)
    email = st.text_input("输入邮箱地址 (NCBI API 要求)", placeholder="your@email.com")
    search_button = st.button("开始搜索")
    
    st.header("研究主题图例")
    st.markdown("- 🟣 基因组选择")
    st.markdown("- 🟢 人工智能")
    st.markdown("- 🔵 作物遗传")
    st.markdown("- 🟠 分子标记")
    st.markdown("- 🟣 数量遗传")
    st.markdown("- 🔵 基因编辑")
    st.markdown("- 🟡 生物信息")
    st.markdown("- ⚫ 其他")
    
    st.header("使用说明")
    st.markdown("1. 输入搜索关键词")
    st.markdown("2. 设置最大文献数量")
    st.markdown("3. 输入邮箱地址")
    st.markdown("4. 点击开始搜索")
    st.markdown("5. 查看文献列表和引用网络")

# 主内容区 - 三栏布局
col1, col2, col3 = st.columns([1, 1, 2])

# 文献列表区域
with col1:
    st.header("文献列表")
    if 'papers' in st.session_state:
        # 排序选项
        sort_option = st.selectbox("排序方式", ["被引数 (高到低)", "年份 (新到旧)", "标题 (A-Z)"])
        
        # 根据选择排序
        sorted_papers = st.session_state.papers.copy()
        if sort_option == "被引数 (高到低)":
            sorted_papers.sort(key=lambda x: x.get('citations', 0), reverse=True)
        elif sort_option == "年份 (新到旧)":
            sorted_papers.sort(key=lambda x: x.get('year', '0'), reverse=True)
        elif sort_option == "标题 (A-Z)":
            sorted_papers.sort(key=lambda x: x.get('title', ''))
        
        # 显示核心文献
        core_papers = [p for p in sorted_papers if p.get('is_core', False)]
        if core_papers:
            st.subheader("核心文献 (高被引)")
            for paper in core_papers:
                with st.expander(f"{paper['title']}"):
                    st.write(f"作者: {paper['authors']}")
                    st.write(f"期刊: {paper['journal']}")
                    st.write(f"年份: {paper['year']} | PMID: {paper['pmid']} | 被引: {paper['citations']}")
                    st.markdown(f"**{paper['topic']}**")
        
        # 显示其他文献
        other_papers = [p for p in sorted_papers if not p.get('is_core', False)]
        if other_papers:
            st.subheader("其他文献")
            for paper in other_papers:
                with st.expander(f"{paper['title']}"):
                    st.write(f"作者: {paper['authors']}")
                    st.write(f"期刊: {paper['journal']}")
                    st.write(f"年份: {paper['year']} | PMID: {paper['pmid']} | 被引: {paper['citations']}")
                    st.markdown(f"**{paper['topic']}**")
    else:
        st.info("请输入关键词并点击开始搜索")

# 网络统计区域
with col2:
    st.header("网络统计")
    if 'network_data' in st.session_state:
        nodes = st.session_state.network_data.get('nodes', [])
        edges = st.session_state.network_data.get('edges', [])
        
        st.metric("文献总数", len(nodes))
        st.metric("引用关系", len(edges))
        
        core_count = sum(1 for node in nodes if node.get('is_core', False))
        st.metric("核心文献", core_count)
        
        # 主题分布
        st.subheader("主题分布")
        topic_counts = {}
        for node in nodes:
            topic = node.get('topic', '其他')
            topic_counts[topic] = topic_counts.get(topic, 0) + 1
        
        for topic, count in topic_counts.items():
            st.progress(count / len(nodes), f"{topic}: {count}")
    else:
        st.info("请输入关键词并点击开始搜索")

# 可视化区域
with col3:
    st.header("引用网络可视化")
    if 'network_data' in st.session_state:
        # 生成D3.js可视化
        visualization_html = generate_d3_visualization(st.session_state.network_data)
        st.components.v1.html(visualization_html, height=800, scrolling=True)
    else:
        st.info("请输入关键词并点击开始搜索")

# 缓存API结果
@st.cache_data(ttl=3600)
def search_papers_with_cache(keyword, max_results, email):
    """
    缓存API搜索结果
    """
    client = PubMedAPIClient(email)
    # 搜索文献
    pmids = client.search_papers(keyword, max_results)
    if not pmids:
        return [], []
    # 获取文献详情
    papers = client.fetch_paper_details(pmids)
    # 获取引用关系
    edges = client.get_citation_relations(pmids)
    return papers, edges

# 搜索逻辑
if search_button and search_keyword and email:
    with st.spinner("正在搜索文献..."):
        try:
            # 使用缓存搜索
            papers, edges = search_papers_with_cache(search_keyword, max_papers, email)
            
            if not papers:
                st.error("未匹配到文献，请尝试其他关键词")
            else:
                # 分析引用网络
                network_data = analyzer.analyze(papers, edges)
                
                # 存储到会话状态
                st.session_state.papers = network_data['nodes']
                st.session_state.network_data = network_data
                
                st.success(f"搜索完成，找到 {len(papers)} 篇文献")
                
        except Exception as e:
            st.error(f"搜索过程中出现错误: {str(e)}")
elif search_button and not email:
    st.error("请输入邮箱地址")
