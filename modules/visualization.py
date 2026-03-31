import json

def generate_d3_visualization(network_data):
    """
    生成D3.js力导向图可视化HTML
    :param network_data: 包含nodes和edges的网络数据
    :return: 完整的HTML字符串
    """
    # 转换数据为JSON格式
    nodes_json = json.dumps(network_data['nodes'])
    edges_json = json.dumps(network_data['edges'])
    
    # D3.js可视化HTML模板
    html_template = f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>学术文献引用网络</title>
        <script src="https://d3js.org/d3.v7.min.js"></script>
        <style>
            body {{
                margin: 0;
                font-family: Arial, sans-serif;
                background-color: #f5f5f5;
            }}
            
            #network-container {{
                width: 100%;
                height: 800px;
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 4px;
            }}
            
            .node {{
                cursor: pointer;
            }}
            
            .node core {{
                stroke: #000;
                stroke-width: 2px;
            }}
            
            .link {{
                stroke: #999;
                stroke-opacity: 0.6;
            }}
            
            .tooltip {{
                position: absolute;
                padding: 10px;
                background: rgba(255, 255, 255, 0.9);
                border: 1px solid #ddd;
                border-radius: 4px;
                pointer-events: none;
                max-width: 400px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                font-size: 12px;
                z-index: 1000;
            }}
            
            .controls {{
                position: absolute;
                top: 10px;
                left: 10px;
                background: white;
                padding: 10px;
                border: 1px solid #ddd;
                border-radius: 4px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                z-index: 100;
            }}
            
            button {{
                margin: 5px;
                padding: 5px 10px;
                border: 1px solid #ddd;
                border-radius: 4px;
                background: #f8f8f8;
                cursor: pointer;
            }}
            
            button:hover {{
                background: #e8e8e8;
            }}
            
            button.active {{
                background: #4CAF50;
                color: white;
                border-color: #4CAF50;
            }}
        </style>
    </head>
    <body>
        <div id="network-container"></div>
        
        <div class="controls">
            <button id="toggle-core">显示核心文献</button>
            <button id="reset">重置视图</button>
        </div>
        
        <div class="tooltip" style="display: none;"></div>
        
        <script>
            // 网络数据
            const nodes = {nodes_json};
            const links = {edges_json};
            
            // 容器尺寸
            const width = document.getElementById('network-container').clientWidth;
            const height = document.getElementById('network-container').clientHeight;
            
            // 创建SVG
            const svg = d3.select('#network-container')
                .append('svg')
                .attr('width', width)
                .attr('height', height);
            
            // 创建力导向图
            const simulation = d3.forceSimulation(nodes)
                .force('link', d3.forceLink(links).id(d => d.id).distance(100))
                .force('charge', d3.forceManyBody().strength(-300))
                .force('center', d3.forceCenter(width / 2, height / 2))
                .force('collision', d3.forceCollide().radius(d => d.size + 5));
            
            // 创建箭头标记
            svg.append('defs').selectAll('marker')
                .data(['end'])
                .enter().append('marker')
                .attr('id', d => d)
                .attr('viewBox', '0 -5 10 10')
                .attr('refX', 20)
                .attr('refY', 0)
                .attr('markerWidth', 6)
                .attr('markerHeight', 6)
                .attr('orient', 'auto')
                .append('path')
                .attr('fill', '#999')
                .attr('d', 'M0,-5L10,0L0,5');
            
            // 创建连接线
            const link = svg.append('g')
                .selectAll('line')
                .data(links)
                .enter().append('line')
                .attr('class', 'link')
                .attr('marker-end', 'url(#end)');
            
            // 创建节点
            const node = svg.append('g')
                .selectAll('circle')
                .data(nodes)
                .enter().append('circle')
                .attr('class', 'node')
                .attr('r', d => d.size)
                .attr('fill', d => d.color)
                .attr('stroke', d => d.is_core ? '#000' : 'none')
                .attr('stroke-width', d => d.is_core ? 2 : 0)
                .call(d3.drag()
                    .on('start', dragstarted)
                    .on('drag', dragged)
                    .on('end', dragended));
            
            // 鼠标事件
            node.on('mouseover', function(event, d) {{
                d3.select('.tooltip')
                    .style('display', 'block')
                    .html(`
                        <strong>标题:</strong> ${'${d.title}'}<br>
                        <strong>作者:</strong> ${'${d.authors}'}<br>
                        <strong>期刊:</strong> ${'${d.journal}'}<br>
                        <strong>年份:</strong> ${'${d.year}'}<br>
                        <strong>被引数:</strong> ${'${d.citations}'}<br>
                        <strong>主题:</strong> ${'${d.topic}'}<br>
                        <strong>PMID:</strong> ${'${d.id}'}
                    `)
                    .style('left', (event.pageX + 10) + 'px')
                    .style('top', (event.pageY - 10) + 'px');
            }})
            .on('mouseout', function() {{
                d3.select('.tooltip').style('display', 'none');
            }})
            .on('click', function(event, d) {{
                // 点击节点时的操作
                console.log('Clicked node:', d);
            }});
            
            // 力导向图更新
            simulation.on('tick', () => {{
                link
                    .attr('x1', d => d.source.x)
                    .attr('y1', d => d.source.y)
                    .attr('x2', d => d.target.x)
                    .attr('y2', d => d.target.y);
                
                node
                    .attr('cx', d => d.x)
                    .attr('cy', d => d.y);
            }});
            
            // 拖拽函数
            function dragstarted(event) {{
                if (!event.active) simulation.alphaTarget(0.3).restart();
                event.subject.fx = event.subject.x;
                event.subject.fy = event.subject.y;
            }}
            
            function dragged(event) {
                event.subject.fx = event.x;
                event.subject.fy = event.y;
            }
            
            function dragended(event) {
                if (!event.active) simulation.alphaTarget(0);
                event.subject.fx = null;
                event.subject.fy = null;
            }
            
            // 控制按钮
            document.getElementById('toggle-core').addEventListener('click', function() {
                this.classList.toggle('active');
                const showCoreOnly = this.classList.contains('active');
                
                if (showCoreOnly) {
                    this.textContent = '显示所有文献';
                    // 只显示核心文献
                    node.style('display', d => d.is_core ? 'block' : 'none');
                    link.style('display', d => (d.source.is_core && d.target.is_core) ? 'block' : 'none');
                } else {
                    this.textContent = '显示核心文献';
                    // 显示所有文献
                    node.style('display', 'block');
                    link.style('display', 'block');
                }
            }});
            
            document.getElementById('reset').addEventListener('click', function() {
                // 重置视图
                simulation.alpha(1).restart();
                
                // 重置控制按钮
                const toggleButton = document.getElementById('toggle-core');
                toggleButton.classList.remove('active');
                toggleButton.textContent = '显示核心文献';
                
                // 显示所有文献
                node.style('display', 'block');
                link.style('display', 'block');
            });
            
            // 响应窗口大小变化
            window.addEventListener('resize', function() {
                const newWidth = document.getElementById('network-container').clientWidth;
                const newHeight = document.getElementById('network-container').clientHeight;
                
                svg.attr('width', newWidth).attr('height', newHeight);
                simulation.force('center', d3.forceCenter(newWidth / 2, newHeight / 2));
                simulation.alpha(0.3).restart();
            });
        </script>
    </body>
    </html>
    '''
    
    return html_template
