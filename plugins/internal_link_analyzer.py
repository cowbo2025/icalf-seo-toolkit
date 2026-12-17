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
Internal Link Analyzer插件
Analyze internal link structure and quality with link optimization suggestions
"""

import json
import re
import sys
from typing import Dict, List, Any, Set
from urllib.parse import urljoin, urlparse, urlunparse
from collections import defaultdict, Counter

class InternalLinkAnalyzer:
    """Internal Link Analyzer主类"""
    
    def __init__(self):
        self.name = "Internal Link Analyzer"
        self.version = "1.0.0"
        self.description = "Analyze internal link structure and quality with link optimization suggestions"
        self.author = "SeoTools Team"
        
    def analyze_internal_links(self, html_content: str, base_url: str, url: str = "") -> Dict[str, Any]:
        """
        分析内部链接
        
        Args:
            html_content: HTML内容
            base_url: 网站基础URL
            url: 当前页面URL
            
        Returns:
            包含内部链接分析结果的字典
        """
        try:
            # 提取所有链接
            all_links = self._extract_all_links(html_content)
            
            # 分类链接
            link_categories = self._categorize_links(all_links, base_url)
            
            # 分析内部链接
            internal_links = self._analyze_internal_link_structure(link_categories["internal"], base_url)
            
            # 分析链接质量
            link_quality = self._analyze_link_quality(link_categories["internal"], html_content)
            
            # 计算链接评分
            link_score = self._calculate_link_score(internal_links, link_quality)
            
            # 生成优化建议
            recommendations = self._generate_recommendations(internal_links, link_quality, link_score)
            
            result = {
                "url": url,
                "base_url": base_url,
                "link_categories": link_categories,
                "internal_links": internal_links,
                "link_quality": link_quality,
                "link_score": link_score,
                "recommendations": recommendations,
                "analysis_summary": self._generate_summary(internal_links, link_score)
            }
            
            return result
            
        except Exception as e:
            return {
                "error": f"Internal link analysis failed: {str(e)}",
                "url": url
            }
    
    def _extract_all_links(self, html: str) -> List[Dict[str, Any]]:
        """提取所有链接"""
        links = []
        
        # 提取a标签链接
        a_pattern = r'<a[^>]*href=["\']([^"\']*)["\'][^>]*>([^<]*)</a>'
        a_matches = re.findall(a_pattern, html, re.IGNORECASE)
        
        for href, text in a_matches:
            links.append({
                "type": "anchor",
                "url": href,
                "text": text.strip(),
                "anchor_text": text.strip(),
                "is_internal": False,  # 稍后判断
                "is_nofollow": "nofollow" in html[:html.find(href)].lower(),
                "is_sponsored": "sponsored" in html[:html.find(href)].lower(),
                "is_ugc": "ugc" in html[:html.find(href)].lower()
            })
        
        # 提取图片链接
        img_pattern = r'<img[^>]*src=["\']([^"\']*)["\'][^>]*alt=["\']([^"\']*)["\'][^>]*>'
        img_matches = re.findall(img_pattern, html, re.IGNORECASE)
        
        for src, alt in img_matches:
            links.append({
                "type": "image",
                "url": src,
                "text": alt.strip(),
                "anchor_text": alt.strip(),
                "is_internal": False,
                "is_nofollow": False,
                "is_sponsored": False,
                "is_ugc": False
            })
        
        return links
    
    def _categorize_links(self, links: List[Dict[str, Any]], base_url: str) -> Dict[str, Any]:
        """分类链接"""
        internal_links = []
        external_links = []
        relative_links = []
        absolute_links = []
        
        base_domain = urlparse(base_url).netloc
        
        for link in links:
            url = link["url"]
            
            # 跳过空链接和锚点链接
            if not url or url.startswith("#"):
                continue
            
            # 判断是否为内部链接
            if url.startswith("http"):
                parsed_url = urlparse(url)
                if parsed_url.netloc == base_domain:
                    link["is_internal"] = True
                    internal_links.append(link)
                    absolute_links.append(link)
                else:
                    external_links.append(link)
            else:
                # 相对链接
                link["is_internal"] = True
                internal_links.append(link)
                relative_links.append(link)
        
        return {
            "internal": internal_links,
            "external": external_links,
            "relative": relative_links,
            "absolute": absolute_links,
            "total_internal": len(internal_links),
            "total_external": len(external_links),
            "total_relative": len(relative_links),
            "total_absolute": len(absolute_links)
        }
    
    def _analyze_internal_link_structure(self, internal_links: List[Dict[str, Any]], base_url: str) -> Dict[str, Any]:
        """分析内部链接结构"""
        if not internal_links:
            return {
                "link_count": 0,
                "unique_pages": 0,
                "link_depth": 0,
                "link_distribution": {},
                "top_linked_pages": [],
                "orphan_pages": [],
                "link_patterns": {}
            }
        
        # 统计链接到不同页面的数量
        page_links = defaultdict(int)
        link_texts = defaultdict(int)
        
        for link in internal_links:
            # 标准化URL
            normalized_url = self._normalize_url(link["url"], base_url)
            page_links[normalized_url] += 1
            
            if link["anchor_text"]:
                link_texts[link["anchor_text"]] += 1
        
        # 计算链接深度
        link_depth = self._calculate_link_depth(page_links, base_url)
        
        # 获取最常被链接的页面
        top_linked_pages = sorted(page_links.items(), key=lambda x: x[1], reverse=True)[:10]
        
        # 分析链接模式
        link_patterns = self._analyze_link_patterns(internal_links)
        
        return {
            "link_count": len(internal_links),
            "unique_pages": len(page_links),
            "link_depth": link_depth,
            "link_distribution": dict(page_links),
            "top_linked_pages": [{"url": url, "count": count} for url, count in top_linked_pages],
            "link_texts": dict(link_texts),
            "link_patterns": link_patterns
        }
    
    def _normalize_url(self, url: str, base_url: str) -> str:
        """标准化URL"""
        if not url.startswith("http"):
            url = urljoin(base_url, url)
        
        # 移除查询参数和锚点
        parsed = urlparse(url)
        normalized = urlunparse((
            parsed.scheme,
            parsed.netloc,
            parsed.path,
            "",
            "",
            ""
        ))
        
        # 移除尾部斜杠
        if normalized.endswith("/") and len(normalized) > 1:
            normalized = normalized.rstrip("/")
        
        return normalized
    
    def _calculate_link_depth(self, page_links: Dict[str, int], base_url: str) -> int:
        """计算链接深度"""
        if not page_links:
            return 0
        
        max_depth = 0
        base_path = urlparse(base_url).path
        
        for url in page_links.keys():
            parsed = urlparse(url)
            path = parsed.path
            
            if path == base_path:
                depth = 0
            else:
                # 计算路径层级
                depth = len([p for p in path.split("/") if p])
            
            max_depth = max(max_depth, depth)
        
        return max_depth
    
    def _analyze_link_patterns(self, internal_links: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析链接模式"""
        patterns = {
            "nofollow_count": sum(1 for link in internal_links if link["is_nofollow"]),
            "sponsored_count": sum(1 for link in internal_links if link["is_sponsored"]),
            "ugc_count": sum(1 for link in internal_links if link["is_ugc"]),
            "image_links": sum(1 for link in internal_links if link["type"] == "image"),
            "text_links": sum(1 for link in internal_links if link["type"] == "anchor"),
            "empty_anchor_text": sum(1 for link in internal_links if not link["anchor_text"])
        }
        
        return patterns
    
    def _analyze_link_quality(self, internal_links: List[Dict[str, Any]], html_content: str) -> Dict[str, Any]:
        """分析链接质量"""
        if not internal_links:
            return {
                "quality_score": 0,
                "issues": [],
                "best_practices": []
            }
        
        issues = []
        best_practices = []
        
        # 检查空锚点文本
        empty_anchors = [link for link in internal_links if not link["anchor_text"]]
        if empty_anchors:
            issues.append(f"Found {len(empty_anchors)} links with empty anchor text")
        
        # 检查重复链接
        url_counts = Counter(link["url"] for link in internal_links)
        duplicate_urls = [url for url, count in url_counts.items() if count > 1]
        if duplicate_urls:
            issues.append(f"Found {len(duplicate_urls)} duplicate internal links")
        
        # 检查链接文本长度
        short_texts = [link for link in internal_links if link["anchor_text"] and len(link["anchor_text"]) < 3]
        if short_texts:
            issues.append(f"Found {len(short_texts)} links with overly short anchor text")
        
        # 检查最佳实践
        descriptive_texts = [link for link in internal_links if link["anchor_text"] and len(link["anchor_text"]) >= 5]
        if descriptive_texts:
            best_practices.append(f"{len(descriptive_texts)} descriptive anchor texts")
        
        # 计算质量评分
        total_links = len(internal_links)
        issue_score = len(issues) * 10
        quality_score = max(0, 100 - issue_score)
        
        return {
            "quality_score": quality_score,
            "issues": issues,
            "best_practices": best_practices,
            "total_links": total_links,
            "issue_count": len(issues),
            "best_practice_count": len(best_practices)
        }
    
    def _calculate_link_score(self, internal_links: Dict[str, Any], link_quality: Dict[str, Any]) -> Dict[str, Any]:
        """计算链接评分"""
        # 基础评分
        base_score = 0
        
        # 链接数量评分
        link_count = internal_links.get("link_count", 0)
        if link_count >= 10:
            base_score += 25
        elif link_count >= 5:
            base_score += 15
        elif link_count > 0:
            base_score += 10
        
        # 唯一页面评分
        unique_pages = internal_links.get("unique_pages", 0)
        if unique_pages >= 5:
            base_score += 25
        elif unique_pages >= 2:
            base_score += 15
        elif unique_pages > 0:
            base_score += 10
        
        # 链接深度评分
        link_depth = internal_links.get("link_depth", 0)
        if link_depth >= 3:
            base_score += 20
        elif link_depth >= 2:
            base_score += 15
        elif link_depth > 0:
            base_score += 10
        
        # 质量评分
        quality_score = link_quality.get("quality_score", 0)
        base_score += quality_score * 0.3
        
        # 限制最高分
        total_score = min(100, base_score)
        
        return {
            "total_score": round(total_score, 1),
            "grade": self._get_link_grade(total_score),
            "color": self._get_score_color(total_score),
            "breakdown": {
                "link_count_score": min(25, link_count * 2.5),
                "unique_pages_score": min(25, unique_pages * 5),
                "link_depth_score": min(20, link_depth * 6.67),
                "quality_score": quality_score * 0.3
            }
        }
    
    def _get_link_grade(self, score: float) -> str:
        """获取链接等级"""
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
    
    def _generate_recommendations(self, internal_links: Dict[str, Any], link_quality: Dict[str, Any], link_score: Dict[str, Any]) -> List[str]:
        """Generate recommendations"""
        recommendations = []
        
        # 基于链接数量的建议
        link_count = internal_links.get("link_count", 0)
        if link_count < 5:
            recommendations.append("Few internal links — add links to related pages")
        elif link_count > 50:
            recommendations.append("Many internal links — avoid over-linking")
        
        # 基于唯一页面的建议
        unique_pages = internal_links.get("unique_pages", 0)
        if unique_pages < 3:
            recommendations.append("Few distinct linked pages — add more relevant internal links")
        
        # 基于链接深度的建议
        link_depth = internal_links.get("link_depth", 0)
        if link_depth < 2:
            recommendations.append("Shallow link depth — add links to deeper pages")
        
        # 基于质量问题的建议
        issues = link_quality.get("issues", [])
        for issue in issues:
            recommendations.append(issue)
        
        # 基于最佳实践的建议
        if link_count > 0:
            recommendations.append("Ensure every link has descriptive anchor text")
            recommendations.append("Avoid meaningless anchors such as 'click here' or 'more'")
            recommendations.append("Use rel=nofollow for paid or user-generated links")
        
        # 基于评分的建议
        if link_score["total_score"] < 60:
            recommendations.append("Internal linking needs a major overhaul — rethink the site architecture")
        elif link_score["total_score"] < 80:
            recommendations.append("Internal linking needs improvement — apply the suggestions above")
        
        return recommendations[:15]  # 限制建议数量
    
    def _generate_summary(self, internal_links: Dict[str, Any], link_score: Dict[str, Any]) -> str:
        """生成分析摘要"""
        link_count = internal_links.get("link_count", 0)
        unique_pages = internal_links.get("unique_pages", 0)
        link_depth = internal_links.get("link_depth", 0)
        
        summary = f"Page contains {link_count} internal links, "
        summary += f"Links to {unique_pages} distinct pages, "
        summary += f"maximum link depth is {link_depth}."
        summary += f"Internal link structure score: {link_score['total_score']}/100, grade {link_score['grade']}."
        
        if link_score["total_score"] >= 80:
            summary += "Internal linking is good, aiding UX and SEO."
        elif link_score["total_score"] >= 60:
            summary += "Internal linking needs improvement — apply the suggestions above."
        else:
            summary += "Internal linking is poor — prioritize fixes to improve overall site quality."
        
        return summary

# 插件入口点
def create_plugin():
    """Create plugin instance"""
    return InternalLinkAnalyzer()

if __name__ == "__main__":
    # 测试代码
    plugin = create_plugin()
    print(f"Plugin: {plugin.name}")
    print(f"Version: {plugin.version}")
    print(f"Description: {plugin.description}")
    print(f"Author: {plugin.author}")
    
    # 测试分析功能
    test_html = """
    <html>
    <head><title>测试页面</title></head>
    <body>
        <h1>测试页面</h1>
        <p>这是一个用于测试Internal Link Analyzer的页面。</p>
        
        <nav>
            <a href="/home">首页</a>
            <a href="/about">关于我们</a>
            <a href="/products">产品服务</a>
            <a href="/contact">联系我们</a>
        </nav>
        
        <main>
            <h2>产品介绍</h2>
            <p>我们提供多种产品和服务：</p>
            <ul>
                <li><a href="/products/web-design">网站设计</a></li>
                <li><a href="/products/seo">SEO优化</a></li>
                <li><a href="/products/marketing">网络营销</a></li>
            </ul>
            
            <p>了解more信息，请<a href="/about">click here</a>。</p>
            
            <img src="/images/logo.png" alt="公司标志" />
        </main>
        
        <footer>
            <a href="/privacy">隐私政策</a>
            <a href="/terms">服务条款</a>
        </footer>
    </body>
    </html>
    """
    
    # 获取命令行参数或使用默认值
    if len(sys.argv) > 1:
        # 从命令行参数获取URL
        test_url = sys.argv[1]
        # 从URL中提取基础URL
        from urllib.parse import urlparse
        parsed_url = urlparse(test_url)
        test_base_url = f"{parsed_url.scheme}://{parsed_url.netloc}"
    else:
        # 使用默认测试URL
        test_url = "https://www.w3schools.com"
        test_base_url = "https://www.w3schools.com"
    
    print(f"Analyzing URL: {test_url}")
    _host_html = sys.argv[2] if len(sys.argv) > 2 else ""
    if _host_html:
        test_html = _host_html
    result = plugin.analyze_internal_links(test_html, test_base_url, test_url)
    print("\nTest results:")
    print(json.dumps(result, ensure_ascii=False, indent=2))
