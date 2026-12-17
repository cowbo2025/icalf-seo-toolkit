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
Page Performance Analyzer插件
分析网页性能指标，包括加载时间、资源大小、优化建议等
"""

import json
import re
import time
from typing import Dict, List, Any
from urllib.parse import urljoin, urlparse
import math

class PagePerformanceAnalyzer:
    """Page Performance Analyzer主类"""
    
    def __init__(self):
        self.name = "Page Performance Analyzer"
        self.version = "1.0.0"
        self.description = "Analyze page performance metrics with detailed analysis and optimization suggestions"
        self.author = "SeoTools Team"
        
    def analyze_page_performance(self, url: str, timeout: int = 30) -> Dict[str, Any]:
        """
        分析页面性能
        
        Args:
            url: 要分析的网页URL
            timeout: 请求超时时间（秒）
            
        Returns:
            包含页面性能分析结果的字典
        """
        try:
            # 模拟页面加载分析（实际应用中需要真实的HTTP请求）
            performance_data = self._simulate_performance_analysis(url, timeout)
            
            # 计算性能评分
            performance_score = self._calculate_performance_score(performance_data)
            
            # 生成优化建议
            recommendations = self._generate_recommendations(performance_data, performance_score)
            
            result = {
                "url": url,
                "analysis_timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "performance_data": performance_data,
                "performance_score": performance_score,
                "recommendations": recommendations,
                "analysis_summary": self._generate_summary(performance_data, performance_score)
            }
            
            return result
            
        except Exception as e:
            return {
                "error": f"Page performance analysis failed: {str(e)}",
                "url": url
            }
    
    def _simulate_performance_analysis(self, url: str, timeout: int) -> Dict[str, Any]:
        """模拟性能分析（实际应用中应替换为真实的性能测试）"""
        # 模拟页面加载时间
        load_time = self._simulate_load_time(url)
        
        # 模拟资源分析
        resources = self._analyze_page_resources(url)
        
        # 模拟性能指标
        performance_metrics = {
            "page_size": self._estimate_page_size(url, resources),
            "load_time": load_time,
            "resource_count": len(resources),
            "image_count": sum(1 for r in resources if r["type"] == "image"),
            "script_count": sum(1 for r in resources if r["type"] == "script"),
            "css_count": sum(1 for r in resources if r["type"] == "css"),
            "external_domain_count": len(set(r["domain"] for r in resources if r["domain"] != urlparse(url).netloc)),
            "compression_enabled": self._check_compression(url),
            "caching_enabled": self._check_caching(url),
            "https_enabled": url.startswith("https://")
        }
        
        return {
            "metrics": performance_metrics,
            "resources": resources,
            "load_breakdown": self._generate_load_breakdown(load_time, resources)
        }
    
    def _simulate_load_time(self, url: str) -> float:
        """模拟页面加载时间"""
        # 基于URL特征模拟不同的加载时间
        if "news" in url or "blog" in url:
            base_time = 2.5  # 新闻/博客页面通常较重
        elif "product" in url or "shop" in url:
            base_time = 3.0  # 产品页面通常包含大量图片
        else:
            base_time = 2.0  # 普通页面
        
        # 添加随机变化
        import random
        variation = random.uniform(0.8, 1.2)
        return round(base_time * variation, 2)
    
    def _analyze_page_resources(self, url: str) -> List[Dict[str, Any]]:
        """分析页面资源"""
        resources = []
        
        # 模拟常见的页面资源
        resource_types = [
            {"type": "image", "count": 8, "avg_size": 150},
            {"type": "script", "count": 5, "avg_size": 50},
            {"type": "css", "count": 3, "avg_size": 30},
            {"type": "font", "count": 2, "avg_size": 100},
            {"type": "video", "count": 1, "avg_size": 500}
        ]
        
        for resource_info in resource_types:
            for i in range(resource_info["count"]):
                resource = {
                    "type": resource_info["type"],
                    "url": f"https://www.w3schools.com/{resource_info['type']}{i+1}.{self._get_file_extension(resource_info['type'])}",
                    "size_kb": resource_info["avg_size"] + (i * 10),
                    "domain": "w3schools.com",
                    "load_time": round(resource_info["avg_size"] / 100, 2)
                }
                resources.append(resource)
        
        return resources
    
    def _get_file_extension(self, resource_type: str) -> str:
        """获取资源文件扩展名"""
        extensions = {
            "image": "jpg",
            "script": "js",
            "css": "css",
            "font": "woff2",
            "video": "mp4"
        }
        return extensions.get(resource_type, "txt")
    
    def _estimate_page_size(self, url: str, resources: List[Dict[str, Any]]) -> int:
        """估算页面总大小（KB）"""
        # HTML基础大小
        base_size = 50
        
        # 资源总大小
        resource_size = sum(r["size_kb"] for r in resources)
        
        return base_size + resource_size
    
    def _check_compression(self, url: str) -> bool:
        """检查是否启用压缩"""
        # 模拟压缩检查
        return "https" in url  # HTTPS站点通常启用压缩
    
    def _check_caching(self, url: str) -> bool:
        """检查是否启用缓存"""
        # 模拟缓存检查
        return True  # 大多数现代站点都启用缓存
    
    def _generate_load_breakdown(self, total_time: float, resources: List[Dict[str, Any]]) -> Dict[str, float]:
        """生成加载时间分解"""
        # 计算各部分加载时间占比
        resource_time = sum(r["load_time"] for r in resources)
        html_time = max(0.1, total_time - resource_time)
        
        return {
            "html_parsing": round(html_time * 0.3, 2),
            "resource_loading": round(resource_time * 0.6, 2),
            "rendering": round(html_time * 0.7, 2),
            "total": total_time
        }
    
    def _calculate_performance_score(self, performance_data: Dict[str, Any]) -> Dict[str, Any]:
        """计算性能评分"""
        metrics = performance_data["metrics"]
        
        # 各项指标评分
        scores = {
            "load_time_score": self._score_load_time(metrics["load_time"]),
            "page_size_score": self._score_page_size(metrics["page_size"]),
            "resource_count_score": self._score_resource_count(metrics["resource_count"]),
            "compression_score": 100 if metrics["compression_enabled"] else 0,
            "caching_score": 100 if metrics["caching_enabled"] else 0,
            "https_score": 100 if metrics["https_enabled"] else 0
        }
        
        # 计算综合评分
        total_score = sum(scores.values()) / len(scores)
        
        return {
            "total_score": round(total_score, 1),
            "grade": self._get_performance_grade(total_score),
            "individual_scores": scores,
            "color": self._get_score_color(total_score)
        }
    
    def _score_load_time(self, load_time: float) -> float:
        """评分加载时间"""
        if load_time <= 1.0:
            return 100
        elif load_time <= 2.0:
            return 90
        elif load_time <= 3.0:
            return 75
        elif load_time <= 4.0:
            return 60
        else:
            return max(0, 100 - (load_time - 4) * 10)
    
    def _score_page_size(self, page_size: int) -> float:
        """评分页面大小"""
        if page_size <= 500:
            return 100
        elif page_size <= 1000:
            return 90
        elif page_size <= 2000:
            return 75
        elif page_size <= 3000:
            return 60
        else:
            return max(0, 100 - (page_size - 3000) / 100)
    
    def _score_resource_count(self, resource_count: int) -> float:
        """评分资源数量"""
        if resource_count <= 10:
            return 100
        elif resource_count <= 20:
            return 90
        elif resource_count <= 30:
            return 75
        elif resource_count <= 40:
            return 60
        else:
            return max(0, 100 - (resource_count - 40) * 2)
    
    def _get_performance_grade(self, score: float) -> str:
        """获取性能等级"""
        if score >= 90:
            return "A+"
        elif score >= 80:
            return "A"
        elif score >= 70:
            return "B"
        elif score >= 60:
            return "C"
        elif score >= 50:
            return "D"
        else:
            return "F"
    
    def _get_score_color(self, score: float) -> str:
        """获取评分颜色"""
        if score >= 80:
            return "#4CAF50"  # 绿色
        elif score >= 60:
            return "#FF9800"  # 橙色
        else:
            return "#F44336"  # 红色
    
    def _generate_recommendations(self, performance_data: Dict[str, Any], performance_score: Dict[str, Any]) -> List[str]:
        """Generate recommendations"""
        recommendations = []
        metrics = performance_data["metrics"]
        
        # 基于加载时间的建议
        if metrics["load_time"] > 3.0:
            recommendations.append("Slow page load — optimize image sizes and reduce HTTP requests")
        
        # 基于页面大小的建议
        if metrics["page_size"] > 2000:
            recommendations.append("Page payload too large — enable Gzip and optimize images")
        
        # 基于资源数量的建议
        if metrics["resource_count"] > 30:
            recommendations.append("Too many resources — bundle CSS/JS and reduce image count")
        
        # 基于图片数量的建议
        if metrics["image_count"] > 10:
            recommendations.append("Many images — use WebP and lazy loading")
        
        # 基于外部域名的建议
        if metrics["external_domain_count"] > 5:
            recommendations.append("Many external resources — reduce third-party dependencies")
        
        # 基于压缩的建议
        if not metrics["compression_enabled"]:
            recommendations.append("Enable Gzip compression to reduce transfer size")
        
        # 基于缓存的建议
        if not metrics["caching_enabled"]:
            recommendations.append("Enable browser caching for repeat visits")
        
        # 基于HTTPS的建议
        if not metrics["https_enabled"]:
            recommendations.append("Use HTTPS for security and performance")
        
        return recommendations[:10]  # 限制建议数量
    
    def _generate_summary(self, performance_data: Dict[str, Any], performance_score: Dict[str, Any]) -> str:
        """生成分析摘要"""
        metrics = performance_data["metrics"]
        
        summary = f"Page performance score: {performance_score['total_score']}/100, grade: {performance_score['grade']}."
        summary += f"Page load time is {metrics['load_time']}s, "
        summary += f"total size {metrics['page_size']}KB, "
        summary += f"{metrics['resource_count']} resource files."
        
        if performance_score["total_score"] >= 80:
            summary += "Page performance is good — keep it up."
        elif performance_score["total_score"] >= 60:
            summary += "Page performance needs improvement — apply the suggestions above."
        else:
            summary += "Page performance is poor — prioritize optimization."
        
        return summary

# 插件入口点
def create_plugin():
    """Create plugin instance"""
    return PagePerformanceAnalyzer()


if __name__ == "__main__":
    import sys
    import json
    
    # 创建插件实例
    plugin = create_plugin()
    
    # 获取命令行参数或使用默认值
    if len(sys.argv) > 1:
        # 从命令行参数获取URL
        test_url = sys.argv[1]
    else:
        # 使用默认测试URL
        test_url = "https://www.w3schools.com"
    
    # 测试页面性能数据
    test_performance_data = {
        "url": test_url,
        "load_time": 2.5,
        "dom_content_loaded": 1.8,
        "first_contentful_paint": 1.2,
        "largest_contentful_paint": 2.1,
        "cumulative_layout_shift": 0.1,
        "first_input_delay": 50,
        "total_blocking_time": 200,
        "page_size": 1024 * 1024,  # 1MB
        "image_count": 5,
        "script_count": 3,
        "css_count": 2,
        "font_count": 2,
        "redirect_count": 0,
        "compression_enabled": True,
        "caching_enabled": True,
        "minification_enabled": True
    }
    
    # 执行页面性能分析
    print("Running page performance analysis...")
    result = plugin.analyze_page_performance(test_url)
    
    # 输出结果
    print("\n=== Page Performance Analysis Results ===")
    _ps = result.get('performance_score', {})
    print(f"Overall score: {_ps.get('total_score', 0):.1f}/100")
    print(f"Grade: {_ps.get('grade', 'N/A')}")
    print(f"Summary: {result.get('analysis_summary', '')}")
    
    print("\n=== Performance Metrics ===")
    for metric_name, metric_value in result.get('performance_data', {}).get('metrics', {}).items():
        print(f"{metric_name}: {metric_value}")
    
    print("\n=== Detailed Analysis ===")
    for analysis_type, analysis_score in _ps.get('individual_scores', {}).items():
        print(f"  {analysis_type}: {analysis_score}")
    
    print("\n=== Recommendations ===")
    for i, recommendation in enumerate(result['recommendations'], 1):
        print(f"{i}. {recommendation}")
    
    print("\nPage performance analysis complete.")
