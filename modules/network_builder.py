class NetworkBuilder:
    def __init__(self):
        pass
    
    def build_network(self, papers):
        """
        构建引用网络
        :param papers: 文献列表
        :return: 网络数据（节点和边）
        """
        nodes = []
        edges = []
        
        # 创建节点
        for paper in papers:
            node = {
                "id": paper["pmid"],
                "title": paper["title"],
                "authors": paper["authors"],
                "journal": paper["journal"],
                "year": paper["year"],
                "citations": paper["citations"],
                "topic": paper["topic"],
                "is_core": paper.get("is_core", False)
            }
            nodes.append(node)
        
        # 模拟引用关系（实际应用中需要从文献内容中提取）
        # 首先尝试基于被引数识别核心文献
        core_papers = [p for p in papers if p.get("is_core", False)]
        
        # 如果没有核心文献，基于文献索引选择前3篇作为核心文献
        if not core_papers and len(papers) >= 3:
            core_papers = papers[:3]
            # 标记为核心文献
            for paper in core_papers:
                paper["is_core"] = True
        elif not core_papers and len(papers) > 0:
            # 如果文献数量小于3，全部作为核心文献
            core_papers = papers
            for paper in core_papers:
                paper["is_core"] = True
        
        non_core_papers = [p for p in papers if not p.get("is_core", False)]
        
        # 为非核心文献添加对核心文献的引用
        for non_core in non_core_papers:
            for core in core_papers[:2]:  # 每个非核心文献引用前2个核心文献
                edge = {
                    "source": non_core["pmid"],
                    "target": core["pmid"]
                }
                edges.append(edge)
        
        # 为核心文献之间添加引用关系
        for i in range(len(core_papers)):
            for j in range(i + 1, len(core_papers)):
                edge = {
                    "source": core_papers[i]["pmid"],
                    "target": core_papers[j]["pmid"]
                }
                edges.append(edge)
        
        network_data = {
            "nodes": nodes,
            "edges": edges
        }
        
        return network_data
