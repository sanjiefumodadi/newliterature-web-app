import requests
import time
from xml.etree import ElementTree as ET
import random

class PubMedAPIClient:
    def __init__(self, email):
        """
        初始化PubMed API客户端
        :param email: 用户邮箱（NCBI API要求）
        """
        self.base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
        self.email = email
        self.api_key = None  # 可选：添加API key以提高限流阈值
        self.request_delay = 0.35  # 请求间隔，遵循NCBI限流规则（每秒不超过3次）
        self.max_retries = 3  # 最大重试次数
    
    def search_papers(self, keyword, max_results=20):
        """
        关键词检索，返回PMID列表
        :param keyword: 搜索关键词
        :param max_results: 最大返回结果数
        :return: PMID列表
        """
        for retry in range(self.max_retries):
            try:
                # 构建esearch请求
                search_url = f"{self.base_url}esearch.fcgi"
                # 添加时间限制：近十年
                current_year = 2026
                min_year = current_year - 10
                term = f"{keyword}[Title/Abstract] AND {min_year}:{current_year}[Date - Publication]"
                
                params = {
                    "db": "pubmed",
                    "term": term,
                    "retmax": max_results,
                    "retmode": "xml",
                    "usehistory": "y"
                }
                
                if self.email:
                    params["email"] = self.email
                if self.api_key:
                    params["api_key"] = self.api_key
                
                response = requests.get(search_url, params=params, timeout=30)
                response.raise_for_status()  # 检查HTTP错误
                time.sleep(self.request_delay)
                
                # 解析XML响应
                root = ET.fromstring(response.content)
                id_list = [id_elem.text for id_elem in root.findall(".//Id")]
                
                # 过滤被引数大于等于10的文献
                filtered_pmids = []
                for pmid in id_list:
                    citations = self.get_citation_count(pmid)
                    if citations >= 10:
                        filtered_pmids.append(pmid)
                    if len(filtered_pmids) >= max_results:
                        break
                
                return filtered_pmids
                
            except requests.exceptions.Timeout:
                print(f"搜索文献时超时，正在重试 ({retry+1}/{self.max_retries})...")
                time.sleep(random.uniform(1, 3))
                continue
            except requests.exceptions.HTTPError as e:
                print(f"搜索文献时HTTP错误: {str(e)}")
                return []
            except Exception as e:
                print(f"搜索文献时出错: {str(e)}")
                return []
        
        return []
    
    def fetch_paper_details(self, pmid_list):
        """
        获取文献详情（标题、作者、年份、期刊、DOI）
        :param pmid_list: PMID列表
        :return: 文献详情列表
        """
        papers = []
        
        # 分批处理，每批最多100个PMID
        for i in range(0, len(pmid_list), 100):
            batch_ids = pmid_list[i:i+100]
            id_str = ",".join(batch_ids)
            
            for retry in range(self.max_retries):
                try:
                    fetch_url = f"{self.base_url}efetch.fcgi"
                    params = {
                        "db": "pubmed",
                        "id": id_str,
                        "retmode": "xml"
                    }
                    
                    if self.email:
                        params["email"] = self.email
                    if self.api_key:
                        params["api_key"] = self.api_key
                    
                    response = requests.get(fetch_url, params=params, timeout=30)
                    response.raise_for_status()  # 检查HTTP错误
                    time.sleep(self.request_delay)
                    
                    root = ET.fromstring(response.content)
                    
                    for article in root.findall(".//PubmedArticle"):
                        paper = self._parse_article(article)
                        if paper:
                            papers.append(paper)
                    
                    break  # 成功获取，跳出重试循环
                    
                except requests.exceptions.Timeout:
                    print(f"获取文献详情时超时，正在重试 ({retry+1}/{self.max_retries})...")
                    time.sleep(random.uniform(1, 3))
                    continue
                except requests.exceptions.HTTPError as e:
                    print(f"获取文献详情时HTTP错误: {str(e)}")
                    break
                except Exception as e:
                    print(f"获取文献详情时出错: {str(e)}")
                    break
        
        return papers
    
    def get_citation_count(self, pmid):
        """
        核心！通过elink接口正确获取真实被引数
        :param pmid: PMID
        :return: 被引数
        """
        for retry in range(self.max_retries):
            try:
                # 使用elink获取引用信息
                elink_url = f"{self.base_url}elink.fcgi"
                params = {
                    "dbfrom": "pubmed",
                    "id": pmid,
                    "cmd": "neighbor",
                    "linkname": "pubmed_pubmed_citedin"
                }
                
                if self.email:
                    params["email"] = self.email
                if self.api_key:
                    params["api_key"] = self.api_key
                
                response = requests.get(elink_url, params=params, timeout=30)
                response.raise_for_status()  # 检查HTTP错误
                time.sleep(self.request_delay)
                
                # 解析XML响应
                root = ET.fromstring(response.content)
                
                # 解析被引数 - 尝试不同的路径
                # 路径1: LinkSetDb/Count
                linksetdb = root.find(".//LinkSetDb")
                if linksetdb is not None:
                    count_elem = linksetdb.find(".//Count")
                    if count_elem is not None:
                        return int(count_elem.text)
                    
                    # 路径4: 计算Link元素的数量
                    links = linksetdb.findall(".//Link")
                    if links:
                        return len(links)
                
                # 路径2: 直接查找Count
                count_elem = root.find(".//Count")
                if count_elem is not None:
                    return int(count_elem.text)
                
                # 路径3: 查找LinkSet/LinkSetDb/Count
                linkset = root.find(".//LinkSet")
                if linkset is not None:
                    linksetdb = linkset.find(".//LinkSetDb")
                    if linksetdb is not None:
                        count_elem = linksetdb.find(".//Count")
                        if count_elem is not None:
                            return int(count_elem.text)
                        
                        # 路径5: 计算LinkSet/LinkSetDb/Link元素的数量
                        links = linksetdb.findall(".//Link")
                        if links:
                            return len(links)
                
                return 0
                
            except requests.exceptions.Timeout:
                print(f"获取文献 {pmid} 被引数时超时，正在重试 ({retry+1}/{self.max_retries})...")
                time.sleep(random.uniform(1, 3))
                continue
            except requests.exceptions.HTTPError as e:
                print(f"获取文献 {pmid} 被引数时HTTP错误: {str(e)}")
                return 0
            except Exception as e:
                print(f"获取文献 {pmid} 被引数时出错: {str(e)}")
                import traceback
                traceback.print_exc()
                return 0
        
        return 0
    
    def get_citation_relations(self, pmid_list):
        """
        获取文献间的引用/被引用关系，生成网络边
        :param pmid_list: PMID列表
        :return: 边列表
        """
        edges = []
        
        for pmid in pmid_list:
            # 获取引用该文献的其他文献
            cited_by = self._get_cited_by(pmid)
            for cited_pmid in cited_by:
                if cited_pmid in pmid_list:
                    edges.append({
                        "source": cited_pmid,
                        "target": pmid
                    })
        
        return edges
    
    def _get_cited_by(self, pmid):
        """
        获取引用指定文献的其他文献
        :param pmid: PMID
        :return: 引用该文献的PMID列表
        """
        for retry in range(self.max_retries):
            try:
                elink_url = f"{self.base_url}elink.fcgi"
                params = {
                    "dbfrom": "pubmed",
                    "id": pmid,
                    "cmd": "neighbor",
                    "linkname": "pubmed_pubmed_citedin"
                }
                
                if self.email:
                    params["email"] = self.email
                if self.api_key:
                    params["api_key"] = self.api_key
                
                response = requests.get(elink_url, params=params, timeout=30)
                response.raise_for_status()  # 检查HTTP错误
                time.sleep(self.request_delay)
                
                root = ET.fromstring(response.content)
                # 只获取LinkSetDb中的Id元素，避免包含原始PMID
                id_list = []
                linksetdb = root.find(".//LinkSetDb")
                if linksetdb is not None:
                    id_list = [id_elem.text for id_elem in linksetdb.findall(".//Id")]
                
                return id_list
                
            except requests.exceptions.Timeout:
                print(f"获取引用关系时超时，正在重试 ({retry+1}/{self.max_retries})...")
                time.sleep(random.uniform(1, 3))
                continue
            except requests.exceptions.HTTPError as e:
                print(f"获取引用关系时HTTP错误: {str(e)}")
                return []
            except Exception as e:
                print(f"获取引用关系时出错: {str(e)}")
                return []
        
        return []
    
    def _parse_article(self, article):
        """
        解析单篇文献
        :param article: XML元素
        :return: 文献字典
        """
        paper = {}
        
        # 获取PMID
        pmid_elem = article.find(".//PMID")
        if pmid_elem is not None:
            paper["pmid"] = pmid_elem.text
        else:
            return None
        
        # 获取标题
        title_elem = article.find(".//ArticleTitle")
        if title_elem is not None:
            paper["title"] = title_elem.text
        else:
            paper["title"] = ""
        
        # 获取作者
        authors = []
        for author in article.findall(".//Author"):
            last_name = author.find(".//LastName")
            initials = author.find(".//Initials")
            if last_name is not None:
                author_name = last_name.text
                if initials is not None:
                    author_name += f" {initials.text}"
                authors.append(author_name)
        paper["authors"] = ", ".join(authors)
        
        # 获取期刊
        journal_elem = article.find(".//Journal/Title")
        if journal_elem is not None:
            paper["journal"] = journal_elem.text
        else:
            paper["journal"] = ""
        
        # 获取年份
        pub_date = article.find(".//PubDate")
        year_elem = pub_date.find(".//Year")
        if year_elem is not None:
            paper["year"] = year_elem.text
        else:
            paper["year"] = ""
        
        # 获取DOI
        doi_elem = article.find(".//ELocationID[@EIdType='doi']")
        if doi_elem is not None:
            paper["doi"] = doi_elem.text
        else:
            paper["doi"] = ""
        
        # 获取被引数
        paper["citations"] = self.get_citation_count(paper["pmid"])
        
        return paper

# 测试用例
if __name__ == "__main__":
    # 初始化客户端
    client = PubMedAPIClient("your@email.com")
    
    # 测试1：搜索文献
    print("测试1：搜索文献")
    pmids = client.search_papers("genomic selection", max_results=5)
    print(f"找到 {len(pmids)} 篇高被引文献")
    print(f"PMIDs: {pmids}")
    
    # 测试2：获取文献详情
    print("\n测试2：获取文献详情")
    if pmids:
        papers = client.fetch_paper_details(pmids)
        for paper in papers:
            print(f"\nPMID: {paper['pmid']}")
            print(f"标题: {paper['title']}")
            print(f"作者: {paper['authors']}")
            print(f"期刊: {paper['journal']}")
            print(f"年份: {paper['year']}")
            print(f"DOI: {paper['doi']}")
            print(f"被引数: {paper['citations']}")
    
    # 测试3：验证高被引文献
    print("\n测试3：验证高被引文献")
    # 已知高被引文献 PMID: 30048730
    test_pmid = "30048730"
    citations = client.get_citation_count(test_pmid)
    print(f"PMID {test_pmid} 的被引数: {citations}")
    
    # 测试4：获取引用关系
    print("\n测试4：获取引用关系")
    if pmids:
        edges = client.get_citation_relations(pmids)
        print(f"生成 {len(edges)} 条引用关系")
        for edge in edges[:5]:  # 只显示前5条
            print(f"{edge['source']} -> {edge['target']}")
