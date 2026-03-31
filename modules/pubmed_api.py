import requests
import time
from xml.etree import ElementTree as ET

class PubMedAPI:
    def __init__(self):
        self.base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
        self.email = "your@email.com"  # 建议用户替换为自己的邮箱
        self.api_key = None  # 可选：添加API key以提高限流阈值
        self.request_delay = 0.3  # 请求间隔，避免触发限流
    
    def search_papers(self, keyword, max_papers=20):
        """
        通过关键词搜索PubMed文献
        :param keyword: 搜索关键词
        :param max_papers: 最大返回文献数
        :return: 文献列表
        """
        try:
            # 构建esearch请求
            search_url = f"{self.base_url}esearch.fcgi"
            params = {
                "db": "pubmed",
                "term": keyword,
                "retmax": max_papers,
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
            
            if not id_list:
                return []
            
            # 使用efetch获取文献详情
            return self._fetch_paper_details(id_list)
            
        except requests.exceptions.Timeout:
            print("搜索文献时超时，请检查网络连接")
            return []
        except requests.exceptions.HTTPError as e:
            print(f"搜索文献时HTTP错误: {str(e)}")
            return []
        except Exception as e:
            print(f"搜索文献时出错: {str(e)}")
            return []
    
    def _fetch_paper_details(self, pmid_list):
        """
        获取文献详情
        :param pmid_list: PMID列表
        :return: 文献详情列表
        """
        papers = []
        
        # 分批处理，每批最多100个PMID
        for i in range(0, len(pmid_list), 100):
            batch_ids = pmid_list[i:i+100]
            id_str = ",".join(batch_ids)
            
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
            
            try:
                response = requests.get(fetch_url, params=params, timeout=30)
                response.raise_for_status()  # 检查HTTP错误
                time.sleep(self.request_delay)
                
                root = ET.fromstring(response.content)
                
                for article in root.findall(".//PubmedArticle"):
                    paper = self._parse_article(article)
                    if paper:
                        papers.append(paper)
            except requests.exceptions.Timeout:
                print("获取文献详情时超时，请检查网络连接")
                continue
            except requests.exceptions.HTTPError as e:
                print(f"获取文献详情时HTTP错误: {str(e)}")
                continue
            except Exception as e:
                print(f"获取文献详情时出错: {str(e)}")
                continue
        
        return papers
    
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
        
        # 初始被引数为0
        paper["citations"] = 0
        
        # 简单主题分类
        paper["topic"] = self._classify_topic(paper["title"])
        
        return paper
    
    def get_citations(self, papers):
        """
        获取文献被引数
        :param papers: 文献列表
        :return: 带被引数的文献列表
        """
        for paper in papers:
            if "pmid" in paper:
                citations = self._get_citation_count(paper["pmid"])
                paper["citations"] = citations
                time.sleep(self.request_delay)
        return papers
    
    def _get_citation_count(self, pmid):
        """
        获取单篇文献的被引数
        :param pmid: PMID
        :return: 被引数
        """
        try:
            # 使用elink获取引用信息
            elink_url = f"{self.base_url}elink.fcgi"
            params = {
                "dbfrom": "pubmed",
                "id": pmid,
                "cmd": "link",
                "linkname": "pubmed_pubmed_citedin"
            }
            
            if self.email:
                params["email"] = self.email
            if self.api_key:
                params["api_key"] = self.api_key
            
            response = requests.get(elink_url, params=params, timeout=30)
            response.raise_for_status()  # 检查HTTP错误
            root = ET.fromstring(response.content)
            
            # 解析被引数
            linksetdb = root.find(".//LinkSetDb")
            if linksetdb is not None:
                count_elem = linksetdb.find(".//Count")
                if count_elem is not None:
                    return int(count_elem.text)
            
            return 0
            
        except requests.exceptions.Timeout:
            print(f"获取文献 {pmid} 被引数时超时，请检查网络连接")
            return 0
        except requests.exceptions.HTTPError as e:
            print(f"获取文献 {pmid} 被引数时HTTP错误: {str(e)}")
            return 0
        except Exception as e:
            print(f"获取文献 {pmid} 被引数时出错: {str(e)}")
            return 0
    
    def _classify_topic(self, title):
        """
        简单的主题分类
        :param title: 文献标题
        :return: 主题
        """
        title_lower = title.lower()
        
        if "genomic selection" in title_lower:
            return "基因组选择"
        elif "artificial intelligence" in title_lower or "machine learning" in title_lower:
            return "人工智能育种"
        elif "crop" in title_lower or "plant" in title_lower:
            return "作物遗传改良"
        elif "molecular marker" in title_lower:
            return "分子标记辅助"
        elif "quantitative" in title_lower:
            return "数量遗传学"
        else:
            return "其他"
