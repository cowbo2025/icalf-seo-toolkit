#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ============================================================================= 
# 合规声明 / COMPLIANCE NOTICE
# 1. 本脚本仅用于分析、审计用户拥有或已获得明确授权的网站。
# 2. 严禁用于未授权扫描、攻击、渗透、压测或任何违法用途。
# 3. 本脚本仅解析调用方传入的 HTML/URL 文本，内置插件不主动发起网络请求。
# 4. 使用者应自行确保遵守目标网站 robots.txt、服务条款及当地法律法规。
# ============================================================================= 

"""
Keyword Density Analyzer插件
分析网页中关键词的密度和分布情况，提供详细的统计数据和可视化建议
"""

import json
import re
from typing import Dict, List, Any, Tuple
from collections import Counter
import math

class KeywordDensityAnalyzer:
    """Keyword Density Analyzer主类"""
    
    def __init__(self):
        self.name = "Keyword Density Analyzer"
        self.version = "1.0.0"
        self.description = "Analyze keyword density and distribution across a page, with SEO recommendations"
        self.author = "SeoTools Team"
        
    def analyze_keyword_density(self, html_content: str, keywords: List[str], url: str = "") -> Dict[str, Any]:
        """
        分析关键词密度
        
        Args:
            html_content: HTML内容
            keywords: 要分析的关键词列表
            url: 网页URL
            
        Returns:
            包含关键词密度分析结果的字典
        """
        try:
            # 清理HTML内容，提取纯文本
            clean_text = self._extract_clean_text(html_content)
            
            # 统计总词数
            total_words = len(clean_text.split())
            
            # 分析每个关键词
            keyword_analysis = {}
            for keyword in keywords:
                keyword_analysis[keyword] = self._analyze_single_keyword(
                    clean_text, keyword, total_words
                )
            
            # 计算整体关键词密度
            overall_density = self._calculate_overall_density(keyword_analysis, total_words)
            
            # 生成优化建议
            recommendations = self._generate_recommendations(keyword_analysis, overall_density)
            
            result = {
                "url": url,
                "total_words": total_words,
                "keywords_analyzed": keywords,
                "keyword_analysis": keyword_analysis,
                "overall_density": overall_density,
                "density_chart_data": self._generate_chart_data(keyword_analysis),
                "recommendations": recommendations,
                "analysis_summary": self._generate_summary(keyword_analysis, overall_density)
            }
            
            return result
            
        except Exception as e:
            return {
                "error": f"Keyword density analysis failed: {str(e)}",
                "url": url
            }
    
    def _extract_clean_text(self, html: str) -> str:
        """提取清理后的文本内容"""
        # 移除HTML标签
        text = re.sub(r'<[^>]+>', '', html)
        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text).strip()
        # 移除特殊字符，保留中文、英文、数字
        text = re.sub(r'[^\w\s\u4e00-\u9fff]', ' ', text)
        return text
    
    def _analyze_single_keyword(self, text: str, keyword: str, total_words: int) -> Dict[str, Any]:
        """分析单个关键词"""
        # 转换为小写进行匹配
        text_lower = text.lower()
        keyword_lower = keyword.lower()
        
        # 计算关键词出现次数
        occurrences = text_lower.count(keyword_lower)
        
        # 计算密度
        density = (occurrences / total_words * 100) if total_words > 0 else 0
        
        # 查找关键词位置
        positions = self._find_keyword_positions(text_lower, keyword_lower)
        
        # 计算分布均匀性
        distribution_score = self._calculate_distribution_score(positions, len(text))
        
        # 分析关键词变体
        variants = self._find_keyword_variants(text, keyword)
        
        return {
            "keyword": keyword,
            "occurrences": occurrences,
            "density": round(density, 3),
            "density_percentage": f"{density:.2f}%",
            "positions": positions[:10],  # 只返回前10个位置
            "distribution_score": round(distribution_score, 2),
            "variants": variants,
            "density_status": self._get_density_status(density),
            "recommendations": self._get_keyword_recommendations(density, occurrences)
        }
    
    def _find_keyword_positions(self, text: str, keyword: str) -> List[int]:
        """查找关键词在文本中的位置"""
        positions = []
        start = 0
        while True:
            pos = text.find(keyword, start)
            if pos == -1:
                break
            positions.append(pos)
            start = pos + 1
        return positions
    
    def _calculate_distribution_score(self, positions: List[int], text_length: int) -> float:
        """计算关键词分布均匀性评分"""
        if len(positions) <= 1:
            return 100.0
        
        # 计算相邻位置之间的间隔
        intervals = []
        for i in range(1, len(positions)):
            intervals.append(positions[i] - positions[i-1])
        
        if not intervals:
            return 100.0
        
        # 计算间隔的标准差，标准差越小分布越均匀
        mean_interval = sum(intervals) / len(intervals)
        variance = sum((x - mean_interval) ** 2 for x in intervals) / len(intervals)
        std_dev = math.sqrt(variance)
        
        # 将标准差转换为0-100的评分
        max_expected_std = text_length / (len(positions) + 1)
        if max_expected_std == 0:
            return 100.0
        
        score = max(0, 100 - (std_dev / max_expected_std * 100))
        return score
    
    def _find_keyword_variants(self, text: str, keyword: str) -> List[str]:
        """查找关键词的变体形式"""
        variants = []
        # 查找包含关键词的短语
        pattern = r'\b\w*\s*' + re.escape(keyword) + r'\s*\w*\b'
        matches = re.findall(pattern, text, re.IGNORECASE)
        
        # 去重并限制数量
        unique_variants = list(set(matches))[:5]
        variants.extend(unique_variants)
        
        return variants
    
    def _get_density_status(self, density: float) -> str:
        """获取密度状态"""
        if density < 0.5:
            return "过低"
        elif density < 1.0:
            return "偏低"
        elif density <= 2.5:
            return "适中"
        elif density <= 3.0:
            return "偏高"
        else:
            return "过高"
    
    def _get_keyword_recommendations(self, density: float, occurrences: int) -> List[str]:
        """获取关键词优化建议"""
        recommendations = []
        
        if density < 0.5:
            if occurrences == 0:
                recommendations.append("Keyword not found — add it to the page")
            else:
                recommendations.append("Keyword density too low — increase occurrences moderately")
        elif density > 3.0:
            recommendations.append("Keyword density too high — may be treated as stuffing")
            recommendations.append("Reduce keyword repetition for more natural copy")
        
        if occurrences > 0:
            if occurrences < 3:
                recommendations.append("Few keyword occurrences — add it to title, description and body")
            elif occurrences > 10:
                recommendations.append("Many keyword occurrences — keep the copy natural")
        
        return recommendations
    
    def _calculate_overall_density(self, keyword_analysis: Dict[str, Any], total_words: int) -> Dict[str, Any]:
        """计算整体关键词密度"""
        total_occurrences = sum(analysis["occurrences"] for analysis in keyword_analysis.values())
        overall_density = (total_occurrences / total_words * 100) if total_words > 0 else 0
        
        return {
            "total_occurrences": total_occurrences,
            "overall_density": round(overall_density, 3),
            "density_percentage": f"{overall_density:.2f}%",
            "status": self._get_density_status(overall_density)
        }
    
    def _generate_chart_data(self, keyword_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """生成图表数据"""
        labels = list(keyword_analysis.keys())
        densities = [analysis["density"] for analysis in keyword_analysis.values()]
        occurrences = [analysis["occurrences"] for analysis in keyword_analysis.values()]
        
        return {
            "labels": labels,
            "densities": densities,
            "occurrences": occurrences,
            "chart_type": "bar"
        }
    
    def _generate_recommendations(self, keyword_analysis: Dict[str, Any], overall_density: Dict[str, Any]) -> List[str]:
        """生成整体优化建议"""
        recommendations = []
        
        # 基于整体密度的建议
        if overall_density["overall_density"] < 1.0:
            recommendations.append("Overall keyword density is low — use target keywords more")
        elif overall_density["overall_density"] > 3.0:
            recommendations.append("Overall keyword density is high — avoid stuffing")
        
        # 基于单个关键词的建议
        for keyword, analysis in keyword_analysis.items():
            if analysis["density_status"] in ["过低", "过高"]:
                recommendations.extend(analysis["recommendations"])
        
        # 去重并限制数量
        unique_recommendations = list(dict.fromkeys(recommendations))
        return unique_recommendations[:10]
    
    def _generate_summary(self, keyword_analysis: Dict[str, Any], overall_density: Dict[str, Any]) -> str:
        """生成分析摘要"""
        total_keywords = len(keyword_analysis)
        optimal_keywords = sum(1 for analysis in keyword_analysis.values() 
                             if analysis["density_status"] == "适中")
        
        summary = f"Analyzed {total_keywords} keywords, "
        summary += f"Overall density is {overall_density['density_percentage']}, "
        summary += f"{optimal_keywords} keywords have appropriate density."
        
        if overall_density["overall_density"] < 1.0:
            summary += "Consider increasing keyword usage."
        elif overall_density["overall_density"] > 3.0:
            summary += "Avoid keyword stuffing and keep copy natural."
        else:
            summary += "Keyword density is well configured."
        
        return summary

# 插件入口点
def create_plugin():
    """Create plugin instance"""
    return KeywordDensityAnalyzer()

if __name__ == "__main__":
    import sys
    import json
    
    # 测试代码
    plugin = create_plugin()
    print(f"Plugin: {plugin.name}")
    print(f"Version: {plugin.version}")
    print(f"Description: {plugin.description}")
    print(f"Author: {plugin.author}")
    
    # 获取命令行参数或使用默认值
    if len(sys.argv) > 1:
        # 从命令行参数获取URL
        test_url = sys.argv[1]
    else:
        # 使用默认测试URL
        test_url = "https://www.w3schools.com"
    
    # 简化的测试HTML内容
    test_html = """
    <html>
    <head><title>SEO优化关键词测试页面</title></head>
    <body>
        <h1>SEO优化指南</h1>
        <p>SEO优化是网站推广的重要手段。关键词密度分析可以帮助我们了解页面的SEO状况。</p>
        <h2>关键词优化技巧</h2>
        <p>关键词密度应该保持在合理范围内。</p>
    </body>
    </html>
    """
    
    test_keywords = ["SEO优化", "关键词密度", "搜索引擎"]
    print(f"Analyzing URL: {test_url}")
    _host_html = sys.argv[2] if len(sys.argv) > 2 else ""
    if _host_html:
        test_html = _host_html
    _host_keywords = sys.argv[3] if len(sys.argv) > 3 else ""
    if _host_keywords:
        test_keywords = [k.strip() for k in _host_keywords.split(",") if k.strip()]
    result = plugin.analyze_keyword_density(test_html, test_keywords, test_url)
    print("\nTest results:")
    print(json.dumps(result, ensure_ascii=False, indent=2))
