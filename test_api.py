import sys
import io

# 设置编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from modules.pubmed_api import PubMedAPI

# 测试PubMed API
print("测试PubMed API调用模块...")

# 初始化API
api = PubMedAPI()

# 测试搜索功能
print("\n测试搜索功能...")
papers = api.search_papers("genomic selection breeding", 5)
print(f"找到 {len(papers)} 篇文献")

# 测试被引数获取
print("\n测试被引数获取...")
papers_with_citations = api.get_citations(papers)

# 打印结果
for i, paper in enumerate(papers_with_citations):
    print(f"\n文献 {i+1}:")
    print(f"标题: {paper['title']}")
    print(f"作者: {paper['authors']}")
    print(f"期刊: {paper['journal']}")
    print(f"年份: {paper['year']}")
    print(f"PMID: {paper['pmid']}")
    print(f"被引数: {paper['citations']}")
    print(f"主题: {paper['topic']}")

print("\n测试完成！")
