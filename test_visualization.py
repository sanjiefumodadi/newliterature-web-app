import sys
import io
import json

# 设置编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from modules.visualization import generate_d3_visualization

# 测试可视化组件
print("测试D3.js交互式可视化组件...")

# 模拟网络数据
network_data = {
    "nodes": [
        {
            "id": "1",
            "title": "Test Paper 1",
            "authors": "Author A, Author B",
            "journal": "Test Journal",
            "year": "2023",
            "citations": 50,
            "topic": "基因组选择",
            "is_core": True
        },
        {
            "id": "2",
            "title": "Test Paper 2",
            "authors": "Author C, Author D",
            "journal": "Test Journal",
            "year": "2023",
            "citations": 30,
            "topic": "人工智能育种",
            "is_core": True
        },
        {
            "id": "3",
            "title": "Test Paper 3",
            "authors": "Author E, Author F",
            "journal": "Test Journal",
            "year": "2023",
            "citations": 10,
            "topic": "作物遗传改良",
            "is_core": False
        }
    ],
    "edges": [
        {
            "source": "3",
            "target": "1"
        },
        {
            "source": "3",
            "target": "2"
        },
        {
            "source": "1",
            "target": "2"
        }
    ]
}

# 生成可视化HTML
try:
    html = generate_d3_visualization(network_data)
    print("\n可视化HTML生成成功！")
    print(f"HTML长度: {len(html)}")
    
    # 保存HTML到文件
    with open("test_visualization.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("\n可视化HTML已保存到 test_visualization.html")
    
except Exception as e:
    print(f"生成可视化时出错: {str(e)}")

print("\n测试完成！")
