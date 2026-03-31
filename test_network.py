import sys
import io

# 设置编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from modules.pubmed_api import PubMedAPI
from modules.network_builder import NetworkBuilder

# 测试网络构建
print("测试文献检索和引用网络构建功能...")

# 初始化API和网络构建器
api = PubMedAPI()
builder = NetworkBuilder()

# 搜索文献
print("\n搜索文献...")
papers = api.search_papers("genomic selection breeding", 10)
print(f"找到 {len(papers)} 篇文献")

# 获取被引数
print("\n获取被引数...")
papers_with_citations = api.get_citations(papers)

# 标记核心文献
for paper in papers_with_citations:
    paper['is_core'] = paper['citations'] > 10

# 构建网络
print("\n构建引用网络...")
network_data = builder.build_network(papers_with_citations)

# 打印网络统计信息
print(f"\n网络统计:")
print(f"节点数: {len(network_data['nodes'])}")
print(f"边数: {len(network_data['edges'])}")

# 打印核心文献
print("\n核心文献:")
for node in network_data['nodes']:
    if node['is_core']:
        print(f"- {node['title']} (被引: {node['citations']})")

print("\n测试完成！")
