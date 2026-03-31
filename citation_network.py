import re
from collections import Counter

class CitationNetworkAnalyzer:
    def __init__(self):
        """
        初始化引用网络分析器
        """
        # 莫兰迪色系（柔和的颜色，适合可视化）
        self.topic_colors = {
            "基因组选择": "#9c89b8",  # 紫色
            "人工智能": "#6d8b74",  # 绿色
            "作物遗传": "#5eaaa8",  # 蓝色
            "分子标记": "#f0a6ca",  # 粉色
            "数量遗传": "#efc3e6",  # 淡紫色
            "基因编辑": "#a8dadc",  # 浅蓝色
            "生物信息": "#ffd670",  # 黄色
            "其他": "#9b9c9d"       # 灰色
        }
        
        # 主题关键词映射
        self.topic_keywords = {
            "基因组选择": ["genomic selection", "genome-wide selection", "GS"],
            "人工智能": ["artificial intelligence", "machine learning", "deep learning", "AI", "ML"],
            "作物遗传": ["crop", "plant", "breeding", "agriculture"],
            "分子标记": ["molecular marker", "marker-assisted", "SNP", "QTL"],
            "数量遗传": ["quantitative genetics", "heritability", "genetic variance"],
            "基因编辑": ["gene editing", "CRISPR", "genome editing"],
            "生物信息": ["bioinformatics", "computational biology", "sequence analysis"]
        }
    
    def analyze(self, papers, edges):
        """
        分析引用网络
        :param papers: 文献列表
        :param edges: 引用关系边列表
        :return: 标准化的网络数据（nodes, edges）
        """
        # 1. 识别核心文献
        papers = self._identify_core_papers(papers)
        
        # 2. 分类研究主题
        papers = self._classify_topics(papers)
        
        # 3. 清洗网络数据
        edges = self._clean_edges(edges, papers)
        
        # 4. 生成标准化的节点和边数据
        nodes = self._generate_nodes(papers)
        edges = self._generate_edges(edges)
        
        return {
            "nodes": nodes,
            "edges": edges
        }
    
    def _identify_core_papers(self, papers):
        """
        识别核心文献
        :param papers: 文献列表
        :return: 标记核心文献的列表
        """
        if not papers:
            return papers
        
        # 按被引数排序
        papers_sorted = sorted(papers, key=lambda x: x.get('citations', 0), reverse=True)
        
        # 计算核心文献数量（前30%或被引数≥20）
        core_threshold = max(int(len(papers) * 0.3), 1)
        
        for i, paper in enumerate(papers):
            # 标记前30%或被引数≥20的文献为核心
            if i < core_threshold or paper.get('citations', 0) >= 20:
                paper['is_core'] = True
            else:
                paper['is_core'] = False
        
        return papers
    
    def _classify_topics(self, papers):
        """
        分类研究主题
        :param papers: 文献列表
        :return: 带主题分类的文献列表
        """
        for paper in papers:
            title = paper.get('title', '').lower()
            topic = self._detect_topic(title)
            paper['topic'] = topic
            paper['color'] = self.topic_colors.get(topic, self.topic_colors['其他'])
        
        return papers
    
    def _detect_topic(self, text):
        """
        基于文本检测研究主题
        :param text: 文献标题或摘要
        :return: 主题
        """
        # 统计每个主题的关键词出现次数
        topic_scores = {}
        
        for topic, keywords in self.topic_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword.lower() in text:
                    score += 1
            topic_scores[topic] = score
        
        # 选择得分最高的主题
        if topic_scores:
            max_topic = max(topic_scores, key=topic_scores.get)
            if topic_scores[max_topic] > 0:
                return max_topic
        
        return "其他"
    
    def _clean_edges(self, edges, papers):
        """
        清洗网络数据
        :param edges: 边列表
        :param papers: 文献列表
        :return: 清洗后的边列表
        """
        if not edges:
            return []
        
        # 获取有效PMID集合
        valid_pmids = {paper['pmid'] for paper in papers}
        
        # 过滤无效引用（确保源和目标都在有效PMID集合中）
        cleaned_edges = []
        edge_set = set()  # 用于去重
        
        for edge in edges:
            source = edge['source']
            target = edge['target']
            
            # 确保源和目标都是有效的
            if source in valid_pmids and target in valid_pmids:
                # 生成唯一键用于去重
                edge_key = f"{source}-{target}"
                if edge_key not in edge_set:
                    edge_set.add(edge_key)
                    cleaned_edges.append(edge)
        
        return cleaned_edges
    
    def _generate_nodes(self, papers):
        """
        生成标准化的节点数据
        :param papers: 文献列表
        :return: 节点列表
        """
        nodes = []
        
        for paper in papers:
            node = {
                "id": paper['pmid'],
                "title": paper['title'],
                "authors": paper['authors'],
                "journal": paper['journal'],
                "year": paper['year'],
                "citations": paper.get('citations', 0),
                "topic": paper.get('topic', '其他'),
                "color": paper.get('color', self.topic_colors['其他']),
                "is_core": paper.get('is_core', False),
                "size": self._calculate_node_size(paper.get('citations', 0))
            }
            nodes.append(node)
        
        return nodes
    
    def _generate_edges(self, edges):
        """
        生成标准化的边数据
        :param edges: 边列表
        :return: 边列表
        """
        standardized_edges = []
        
        for edge in edges:
            standardized_edge = {
                "source": edge['source'],
                "target": edge['target'],
                "value": 1  # 边的权重，默认为1
            }
            standardized_edges.append(standardized_edge)
        
        return standardized_edges
    
    def _calculate_node_size(self, citations):
        """
        根据被引数计算节点大小
        :param citations: 被引数
        :return: 节点大小
        """
        # 节点大小与被引数的平方根成正比
        return max(5, min(30, int(5 + (citations ** 0.5) * 2)))

# 测试用例
if __name__ == "__main__":
    # 模拟测试数据
    test_papers = [
        {
            "pmid": "30048730",
            "title": "Genomic selection in crops: a review",
            "authors": "Author A, Author B",
            "journal": "Plant Breeding",
            "year": "2018",
            "citations": 7
        },
        {
            "pmid": "31000000",
            "title": "Machine learning applications in agriculture",
            "authors": "Author C, Author D",
            "journal": "Agricultural Systems",
            "year": "2019",
            "citations": 15
        },
        {
            "pmid": "32000000",
            "title": "SNP markers for crop improvement",
            "authors": "Author E, Author F",
            "journal": "Molecular Breeding",
            "year": "2020",
            "citations": 10
        },
        {
            "pmid": "33000000",
            "title": "CRISPR-Cas9 in plant breeding",
            "authors": "Author G, Author H",
            "journal": "Plant Biotechnology Journal",
            "year": "2021",
            "citations": 25
        }
    ]
    
    test_edges = [
        {"source": "31000000", "target": "30048730"},
        {"source": "32000000", "target": "30048730"},
        {"source": "33000000", "target": "31000000"},
        {"source": "33000000", "target": "32000000"}
    ]
    
    # 初始化分析器
    analyzer = CitationNetworkAnalyzer()
    
    # 分析网络
    network_data = analyzer.analyze(test_papers, test_edges)
    
    # 打印结果
    print("\n=== 网络分析结果 ===")
    print(f"节点数量: {len(network_data['nodes'])}")
    print(f"边数量: {len(network_data['edges'])}")
    
    print("\n=== 节点信息 ===")
    for node in network_data['nodes']:
        print(f"PMID: {node['id']}")
        print(f"标题: {node['title']}")
        print(f"被引数: {node['citations']}")
        print(f"主题: {node['topic']}")
        print(f"颜色: {node['color']}")
        print(f"核心文献: {node['is_core']}")
        print(f"节点大小: {node['size']}")
        print()
    
    print("\n=== 边信息 ===")
    for edge in network_data['edges']:
        print(f"{edge['source']} -> {edge['target']}")
