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
技术SEO检查器
检查网页的技术SEO要素，包括页面速度、安全性、可访问性等
"""

import re
import json
from typing import Dict, List, Any
from urllib.parse import urlparse


class TechnicalSEOChecker:
    """技术SEO检查器"""
    
    def __init__(self):
        self.name = "技术SEO检查器"
        self.version = "1.0.0"
        self.description = "检查网页的技术SEO要素"
        self.author = "SeoTools Team"
    
    def check_technical_seo(self, html_content: str, url: str = "", check_images: bool = True, check_forms: bool = True) -> Dict[str, Any]:
        """检查技术SEO要素"""
        try:
            # 基础技术检查
            security_check = self._check_security(html_content)
            performance_check = self._check_performance(html_content)
            accessibility_check = self._check_accessibility(html_content)
            crawlability_check = self._check_crawlability(html_content)
            structured_data_check = self._check_structured_data(html_content)
            
            # 计算综合评分
            scores = [
                security_check['score'],
                performance_check['score'],
                accessibility_check['score'],
                crawlability_check['score'],
                structured_data_check['score']
            ]
            overall_score = sum(scores) / len(scores)
            
            # 生成建议
            recommendations = self._generate_recommendations(
                security_check, performance_check, accessibility_check,
                crawlability_check, structured_data_check
            )
            
            return {
                "success": True,
                "overall_score": round(overall_score, 1),
                "grade": self._get_grade(overall_score),
                "security": security_check,
                "performance": performance_check,
                "accessibility": accessibility_check,
                "crawlability": crawlability_check,
                "structured_data": structured_data_check,
                "recommendations": recommendations,
                "summary": self._generate_summary(overall_score, recommendations)
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "overall_score": 0,
                "grade": "F"
            }
    
    def _check_security(self, html_content: str) -> Dict[str, Any]:
        """检查安全性"""
        score = 0
        details = []
        
        # 检查HTTPS
        if 'https://' in html_content or 'https:' in html_content:
            score += 30
            details.append("[OK] 使用HTTPS协议")
        else:
            details.append("[WARNING] 建议使用HTTPS协议")
        
        # 检查安全头
        security_headers = [
            'X-Frame-Options',
            'X-Content-Type-Options',
            'X-XSS-Protection',
            'Strict-Transport-Security',
            'Content-Security-Policy'
        ]
        
        header_count = 0
        for header in security_headers:
            if header.lower() in html_content.lower():
                header_count += 1
        
        if header_count >= 3:
            score += 40
            details.append(f"[OK] 安全头配置良好（{header_count}个）")
        elif header_count > 0:
            score += 20
            details.append(f"[OK] 部分安全头已配置（{header_count}个）")
        else:
            details.append("[WARNING] 建议配置安全头")
        
        # 检查外部链接安全性
        external_links = re.findall(r'href=["\'](https?://[^"\']+)["\']', html_content)
        if external_links:
            score += 30
            details.append(f"[OK] 外部链接使用完整URL（{len(external_links)}个）")
        
        return {
            "score": score,
            "status": "良好" if score >= 80 else "一般" if score >= 60 else "较差",
            "details": details,
            "importance": "高"
        }
    
    def _check_performance(self, html_content: str) -> Dict[str, Any]:
        """检查性能"""
        score = 0
        details = []
        
        # 检查资源优化
        optimization_techniques = {
            'lazy_loading': r'loading=["\']lazy["\']',
            'async_scripts': r'<script[^>]*async[^>]*>',
            'defer_scripts': r'<script[^>]*defer[^>]*>',
            'preload': r'<link[^>]*rel=["\']preload["\'][^>]*>',
            'prefetch': r'<link[^>]*rel=["\']prefetch["\'][^>]*>',
            'dns_prefetch': r'<link[^>]*rel=["\']dns-prefetch["\'][^>]*>'
        }
        
        technique_count = 0
        for name, pattern in optimization_techniques.items():
            if re.search(pattern, html_content, re.IGNORECASE):
                technique_count += 1
        
        if technique_count >= 3:
            score += 40
            details.append(f"[OK] 性能优化技术丰富（{technique_count}项）")
        elif technique_count > 0:
            score += 25
            details.append(f"[OK] 使用部分性能优化技术（{technique_count}项）")
        else:
            details.append("[WARNING] 建议使用性能优化技术")
        
        # 检查资源数量
        css_files = len(re.findall(r'<link[^>]*rel=["\']stylesheet["\'][^>]*>', html_content, re.IGNORECASE))
        js_files = len(re.findall(r'<script[^>]*src=[^>]*>', html_content, re.IGNORECASE))
        img_files = len(re.findall(r'<img[^>]*>', html_content, re.IGNORECASE))
        
        if css_files <= 3:
            score += 20
            details.append("[OK] CSS文件数量合理")
        else:
            details.append(f"[WARNING] CSS文件较多（{css_files}个）")
        
        if js_files <= 3:
            score += 20
            details.append("[OK] JS文件数量合理")
        else:
            details.append(f"[WARNING] JS文件较多（{js_files}个）")
        
        if img_files <= 10:
            score += 20
            details.append("[OK] 图片数量合理")
        else:
            details.append(f"[WARNING] 图片数量较多（{img_files}张）")
        
        return {
            "score": score,
            "status": "良好" if score >= 80 else "一般" if score >= 60 else "较差",
            "details": details,
            "importance": "高"
        }
    
    def _check_accessibility(self, html_content: str) -> Dict[str, Any]:
        """检查可访问性"""
        score = 0
        details = []
        
        # 检查语义化标签
        semantic_tags = ['header', 'nav', 'main', 'article', 'section', 'aside', 'footer']
        semantic_count = sum(len(re.findall(f'<{tag}[^>]*>', html_content, re.IGNORECASE)) for tag in semantic_tags)
        
        if semantic_count >= 3:
            score += 30
            details.append(f"[OK] 语义化标签使用良好（{semantic_count}个）")
        elif semantic_count > 0:
            score += 15
            details.append(f"[OK] 使用部分语义化标签（{semantic_count}个）")
        else:
            details.append("[WARNING] 建议使用语义化标签")
        
        # 检查图片ALT属性
        img_tags = re.findall(r'<img[^>]*>', html_content, re.IGNORECASE)
        img_with_alt = len([img for img in img_tags if 'alt=' in img.lower()])
        
        if img_tags:
            alt_ratio = img_with_alt / len(img_tags)
            if alt_ratio >= 0.9:
                score += 30
                details.append(f"[OK] 图片ALT属性完整（{img_with_alt}/{len(img_tags)}）")
            elif alt_ratio >= 0.7:
                score += 20
                details.append(f"[OK] 大部分图片有ALT属性（{img_with_alt}/{len(img_tags)}）")
            else:
                details.append(f"[WARNING] 图片ALT属性不完整（{img_with_alt}/{len(img_tags)}）")
        
        # 检查表单标签
        form_inputs = re.findall(r'<input[^>]*>', html_content, re.IGNORECASE)
        inputs_with_label = len([input_tag for input_tag in form_inputs if 'id=' in input_tag.lower()])
        
        if form_inputs:
            label_ratio = inputs_with_label / len(form_inputs)
            if label_ratio >= 0.8:
                score += 20
                details.append("[OK] 表单输入标签完整")
            elif label_ratio > 0:
                score += 10
                details.append("[OK] 部分表单有标签")
            else:
                details.append("[WARNING] 表单缺少标签")
        
        # 检查颜色对比度（简单检查）
        if 'color:' in html_content and 'background-color:' in html_content:
            score += 20
            details.append("[OK] 设置了颜色和背景色")
        
        return {
            "score": score,
            "status": "良好" if score >= 80 else "一般" if score >= 60 else "较差",
            "details": details,
            "importance": "中"
        }
    
    def _check_crawlability(self, html_content: str) -> Dict[str, Any]:
        """检查可爬取性"""
        score = 0
        details = []
        
        # 检查robots meta标签
        robots_meta = re.search(r'<meta[^>]*name=["\']robots["\'][^>]*content=["\']([^"\']*)["\'][^>]*>', html_content, re.IGNORECASE)
        
        if robots_meta:
            content = robots_meta.group(1).lower()
            if 'noindex' in content:
                score -= 20
                details.append("[WARNING] 页面被禁止索引")
            elif 'nofollow' in content:
                score -= 10
                details.append("[WARNING] 页面链接被禁止跟踪")
            else:
                score += 30
                details.append("[OK] robots meta标签配置正确")
        else:
            score += 20
            details.append("[OK] 默认允许搜索引擎爬取")
        
        # 检查内部链接
        internal_links = re.findall(r'href=["\']([^"\']*)["\']', html_content)
        internal_count = len([link for link in internal_links if link.startswith('/') or link.startswith('#')])
        
        if internal_count >= 5:
            score += 25
            details.append(f"[OK] 内部链接丰富（{internal_count}个）")
        elif internal_count > 0:
            score += 15
            details.append(f"[OK] 有内部链接（{internal_count}个）")
        else:
            details.append("[WARNING] 缺少内部链接")
        
        # 检查面包屑导航
        breadcrumb_patterns = ['breadcrumb', 'bread-crumb', 'bread_crumb']
        has_breadcrumb = any(pattern in html_content.lower() for pattern in breadcrumb_patterns)
        
        if has_breadcrumb:
            score += 25
            details.append("[OK] 包含面包屑导航")
        else:
            details.append("[WARNING] 建议添加面包屑导航")
        
        # 检查分页
        pagination_patterns = ['pagination', 'pager', 'page-nav']
        has_pagination = any(pattern in html_content.lower() for pattern in pagination_patterns)
        
        if has_pagination:
            score += 20
            details.append("[OK] 包含分页导航")
        
        return {
            "score": max(0, score),
            "status": "良好" if score >= 80 else "一般" if score >= 60 else "较差",
            "details": details,
            "importance": "高"
        }
    
    def _check_structured_data(self, html_content: str) -> Dict[str, Any]:
        """检查结构化数据"""
        score = 0
        details = []
        
        # 检查JSON-LD
        json_ld_count = len(re.findall(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>', html_content, re.IGNORECASE))
        
        if json_ld_count > 0:
            score += 40
            details.append(f"[OK] 包含JSON-LD结构化数据（{json_ld_count}个）")
        else:
            details.append("[WARNING] 建议添加JSON-LD结构化数据")
        
        # 检查微数据
        microdata_count = len(re.findall(r'itemtype=["\']([^"\']*)["\']', html_content))
        
        if microdata_count > 0:
            score += 30
            details.append(f"[OK] 包含微数据结构化数据（{microdata_count}个）")
        
        # 检查RDFa
        rdfa_count = len(re.findall(r'typeof=["\']([^"\']*)["\']', html_content))
        
        if rdfa_count > 0:
            score += 30
            details.append(f"[OK] 包含RDFa结构化数据（{rdfa_count}个）")
        
        # 检查Open Graph
        og_tags = ['og:title', 'og:description', 'og:image', 'og:url']
        og_count = sum(1 for tag in og_tags if tag in html_content.lower())
        
        if og_count >= 3:
            score += 20
            details.append(f"[OK] Open Graph标签完整（{og_count}/4）")
        elif og_count > 0:
            score += 10
            details.append(f"[OK] 部分Open Graph标签（{og_count}/4）")
        else:
            details.append("[WARNING] 建议添加Open Graph标签")
        
        # 检查Twitter Cards
        twitter_tags = ['twitter:card', 'twitter:title', 'twitter:description', 'twitter:image']
        twitter_count = sum(1 for tag in twitter_tags if tag in html_content.lower())
        
        if twitter_count >= 3:
            score += 20
            details.append(f"[OK] Twitter Cards标签完整（{twitter_count}/4）")
        elif twitter_count > 0:
            score += 10
            details.append(f"[OK] 部分Twitter Cards标签（{twitter_count}/4）")
        
        return {
            "score": min(100, score),
            "status": "良好" if score >= 80 else "一般" if score >= 60 else "较差",
            "details": details,
            "importance": "中"
        }
    
    def _generate_recommendations(self, *checks) -> List[str]:
        """生成优化建议"""
        recommendations = []
        
        for check in checks:
            if check['score'] < 60:
                if 'security' in str(check):
                    recommendations.append("加强安全配置，使用HTTPS协议，配置安全头")
                elif 'performance' in str(check):
                    recommendations.append("优化页面性能，减少资源数量，使用懒加载等技术")
                elif 'accessibility' in str(check):
                    recommendations.append("提高可访问性，使用语义化标签，完善图片ALT属性")
                elif 'crawlability' in str(check):
                    recommendations.append("改善可爬取性，添加面包屑导航，优化内部链接")
                elif 'structured_data' in str(check):
                    recommendations.append("添加结构化数据，使用JSON-LD、Open Graph等标签")
        
        if not recommendations:
            recommendations.append("技术SEO配置良好，继续保持当前水平")
        
        return recommendations
    
    def _get_grade(self, score: float) -> str:
        """根据评分获取等级"""
        if score >= 90: return "A+"
        elif score >= 80: return "A"
        elif score >= 70: return "B+"
        elif score >= 60: return "B"
        elif score >= 50: return "C"
        elif score >= 40: return "D"
        else: return "F"
    
    def _generate_summary(self, score: float, recommendations: List[str]) -> str:
        """生成总结"""
        if score >= 80:
            return f"技术SEO优秀（{score}分），配置完善，性能良好"
        elif score >= 60:
            return f"技术SEO一般（{score}分），建议进行优化"
        else:
            return f"技术SEO较差（{score}分），需要重点改进"


def create_plugin():
    """创建插件实例"""
    return TechnicalSEOChecker()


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
    
    # 导入工具函数
    try:
        from plugin_utils import parse_bool
    except ImportError:
        # 如果无法导入工具函数，使用内联版本
        def parse_bool(value, default=True):
            if isinstance(value, bool):
                return value
            if isinstance(value, str):
                value_lower = value.lower().strip()
                if value_lower in ['true', '1', 'yes', 'on', 'enabled', '启用', '是']:
                    return True
                elif value_lower in ['false', '0', 'no', 'off', 'disabled', '禁用', '否']:
                    return False
            return default
    
    # 处理布尔参数（argv[2] 为宿主传入的 html_content，布尔参数顺延到 argv[3]/argv[4]）
    check_images = True
    check_forms = True

    if len(sys.argv) > 3:
        # 处理check_images参数
        check_images = parse_bool(sys.argv[3], True)

    if len(sys.argv) > 4:
        # 处理check_forms参数
        check_forms = parse_bool(sys.argv[4], True)
    
    # 简化的测试HTML内容（仅用于基本功能测试）
    test_html = """
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <title>测试页面</title>
        <meta name="description" content="测试描述">
    </head>
    <body>
        <h1>测试标题</h1>
        <p>测试内容</p>
    </body>
    </html>
    """
    
    # 执行技术SEO检查
    print(f"开始执行技术SEO检查...")
    print(f"分析URL: {test_url}")
    _host_html = sys.argv[2] if len(sys.argv) > 2 else ""
    if _host_html:
        test_html = _host_html
    result = plugin.check_technical_seo(test_html, test_url, check_images, check_forms)
    
    # 输出结果
    print("\n=== 技术SEO检查结果 ===")
    print(f"总体评分: {result['overall_score']:.1f}/100")
    print(f"等级: {result['grade']}")
    print(f"概述: {result['summary']}")
    
    print("\n=== 详细检查 ===")
    check_types = ['security', 'performance', 'accessibility', 'crawlability', 'structured_data']
    for check_type in check_types:
        if check_type in result:
            check_result = result[check_type]
            print(f"\n{check_type}:")
            print(f"  评分: {check_result.get('score', 0):.1f}/100")
            print(f"  状态: {check_result.get('status', 'N/A')}")
            if check_result.get('details'):
                print(f"  详情: {', '.join(check_result['details'])}")
    
    print("\n=== 优化建议 ===")
    for i, recommendation in enumerate(result['recommendations'], 1):
        print(f"{i}. {recommendation}")
    
    print("\n技术SEO检查完成！")
