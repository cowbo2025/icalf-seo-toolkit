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
Image Optimization Analyzer插件
分析网页图片的优化情况，包括ALT属性、尺寸、格式等
"""

import json
import re
from typing import Dict, List, Any
from urllib.parse import urljoin, urlparse
import math

class ImageOptimizationAnalyzer:
    """Image Optimization Analyzer main class"""
    
    def __init__(self):
        self.name = "Image Optimization Analyzer"
        self.version = "1.0.0"
        self.description = "Analyze image optimization status with image SEO recommendations"
        self.author = "SeoTools Team"
        
    def analyze_image_optimization(self, html_content: str, url: str = "") -> Dict[str, Any]:
        """
        Analyze image optimization
        
        Args:
            html_content: HTML内容
            url: 网页URL
            
        Returns:
            包含图片优化分析结果的字典
        """
        try:
            # 提取所有图片
            images = self._extract_all_images(html_content)
            
            # 分析图片优化指标
            optimization_metrics = self._analyze_optimization_metrics(images, url)
            
            # 分析图片SEO要素
            seo_metrics = self._analyze_seo_metrics(images)
            
            # 计算综合评分
            overall_score = self._calculate_overall_score(optimization_metrics, seo_metrics)
            
            # 生成优化建议
            recommendations = self._generate_recommendations(optimization_metrics, seo_metrics, overall_score)
            
            result = {
                "url": url,
                "total_images": len(images),
                "images": images,
                "optimization_metrics": optimization_metrics,
                "seo_metrics": seo_metrics,
                "overall_score": overall_score,
                "recommendations": recommendations,
                "analysis_summary": self._generate_summary(images, overall_score)
            }
            
            return result
            
        except Exception as e:
            return {
                "error": f"Image optimization analysis failed: {str(e)}",
                "url": url
            }
    
    def _extract_all_images(self, html: str) -> List[Dict[str, Any]]:
        """Extract all images"""
        images = []
        
        # 提取img标签
        img_pattern = r'<img[^>]*>'
        img_matches = re.findall(img_pattern, html, re.IGNORECASE)
        
        for img_tag in img_matches:
            image_info = self._parse_image_tag(img_tag)
            if image_info:
                images.append(image_info)
        
        return images
    
    def _parse_image_tag(self, img_tag: str) -> Dict[str, Any]:
        """Parse image tags"""
        # 提取src属性
        src_match = re.search(r'src=["\']([^"\']*)["\']', img_tag, re.IGNORECASE)
        src = src_match.group(1) if src_match else ""
        
        if not src:
            return None
        
        # 提取其他属性
        alt_match = re.search(r'alt=["\']([^"\']*)["\']', img_tag, re.IGNORECASE)
        alt = alt_match.group(1) if alt_match else ""
        
        title_match = re.search(r'title=["\']([^"\']*)["\']', img_tag, re.IGNORECASE)
        title = title_match.group(1) if title_match else ""
        
        width_match = re.search(r'width=["\']([^"\']*)["\']', img_tag, re.IGNORECASE)
        width = width_match.group(1) if width_match else ""
        
        height_match = re.search(r'height=["\']([^"\']*)["\']', img_tag, re.IGNORECASE)
        height = height_match.group(1) if height_match else ""
        
        loading_match = re.search(r'loading=["\']([^"\']*)["\']', img_tag, re.IGNORECASE)
        loading = loading_match.group(1) if loading_match else ""
        
        # 判断是否为装饰性图片
        is_decorative = self._is_decorative_image(alt, src)
        
        # 判断是否为响应式图片
        is_responsive = "srcset" in img_tag.lower() or "sizes" in img_tag.lower()
        
        return {
            "src": src,
            "alt": alt,
            "title": title,
            "width": width,
            "height": height,
            "loading": loading,
            "is_decorative": is_decorative,
            "is_responsive": is_responsive,
            "has_alt": bool(alt),
            "has_title": bool(title),
            "has_dimensions": bool(width and height),
            "has_loading": bool(loading),
            "file_extension": self._get_file_extension(src),
            "is_webp": src.lower().endswith('.webp'),
            "is_svg": src.lower().endswith('.svg')
        }
    
    def _is_decorative_image(self, alt: str, src: str) -> bool:
        """Check whether an image is decorative"""
        # 检查alt属性
        if alt.lower() in ["", "decorative", "decoration", "spacer", "blank"]:
            return True
        
        # 检查文件名
        filename = src.lower()
        decorative_patterns = ["spacer", "blank", "dot", "line", "arrow", "icon", "bullet"]
        for pattern in decorative_patterns:
            if pattern in filename:
                return True
        
        return False
    
    def _get_file_extension(self, src: str) -> str:
        """Get file extension"""
        if "." in src:
            return src.split(".")[-1].lower()
        return ""
    
    def _analyze_optimization_metrics(self, images: List[Dict[str, Any]], url: str) -> Dict[str, Any]:
        """分析图片优化指标"""
        if not images:
            return {
                "total_images": 0,
                "optimized_count": 0,
                "optimization_score": 0,
                "format_distribution": {},
                "dimension_issues": [],
                "size_issues": []
            }
        
        # 统计格式分布
        format_distribution = {}
        for image in images:
            ext = image["file_extension"]
            format_distribution[ext] = format_distribution.get(ext, 0) + 1
        
        # 检查尺寸问题
        dimension_issues = []
        for image in images:
            if not image["has_dimensions"]:
                dimension_issues.append(f"Image {image['src']} is missing width and height attributes")
        
        # 检查现代格式使用
        modern_format_count = sum(1 for img in images if img["is_webp"] or img["is_svg"])
        modern_format_ratio = modern_format_count / len(images) if images else 0
        
        # 检查响应式图片
        responsive_count = sum(1 for img in images if img["is_responsive"])
        responsive_ratio = responsive_count / len(images) if images else 0
        
        # 计算优化评分
        optimization_score = self._calculate_optimization_score(
            images, modern_format_ratio, responsive_ratio
        )
        
        return {
            "total_images": len(images),
            "optimized_count": sum(1 for img in images if self._is_image_optimized(img)),
            "optimization_score": optimization_score,
            "format_distribution": format_distribution,
            "modern_format_ratio": modern_format_ratio,
            "responsive_ratio": responsive_ratio,
            "dimension_issues": dimension_issues,
            "modern_format_count": modern_format_count,
            "responsive_count": responsive_count
        }
    
    def _is_image_optimized(self, image: Dict[str, Any]) -> bool:
        """判断图片是否优化"""
        # 检查是否有ALT属性（非装饰性图片）
        if not image["is_decorative"] and not image["has_alt"]:
            return False
        
        # 检查是否有尺寸属性
        if not image["has_dimensions"]:
            return False
        
        # 检查是否使用现代格式
        if not (image["is_webp"] or image["is_svg"]):
            return False
        
        return True
    
    def _calculate_optimization_score(self, images: List[Dict[str, Any]], modern_format_ratio: float, responsive_ratio: float) -> float:
        """计算优化评分"""
        if not images:
            return 0
        
        score = 0
        
        # 格式优化评分 (40分)
        score += modern_format_ratio * 40
        
        # 响应式图片评分 (30分)
        score += responsive_ratio * 30
        
        # 属性完整性评分 (30分)
        complete_attrs = 0
        for image in images:
            if image["has_dimensions"] and image["has_loading"]:
                complete_attrs += 1
        
        attr_score = (complete_attrs / len(images)) * 30
        score += attr_score
        
        return round(score, 1)
    
    def _analyze_seo_metrics(self, images: List[Dict[str, Any]]) -> Dict[str, Any]:
        """分析图片SEO指标"""
        if not images:
            return {
                "seo_score": 0,
                "alt_text_quality": 0,
                "title_text_quality": 0,
                "seo_issues": [],
                "seo_best_practices": []
            }
        
        # 分析ALT文本质量
        alt_quality_score = self._analyze_alt_text_quality(images)
        
        # 分析TITLE文本质量
        title_quality_score = self._analyze_title_text_quality(images)
        
        # 检查SEO问题
        seo_issues = []
        seo_best_practices = []
        
        # 检查缺少ALT属性的图片
        missing_alt_images = [img for img in images if not img["is_decorative"] and not img["has_alt"]]
        if missing_alt_images:
            seo_issues.append(f"Found {len(missing_alt_images)} non-decorative images missing ALT attributes")
        
        # 检查装饰性图片的ALT属性
        decorative_with_alt = [img for img in images if img["is_decorative"] and img["has_alt"]]
        if decorative_with_alt:
            seo_issues.append(f"Found {len(decorative_with_alt)} decorative images with unnecessary ALT text")
        
        # 检查最佳实践
        descriptive_alt_count = sum(1 for img in images if img["has_alt"] and len(img["alt"]) >= 5)
        if descriptive_alt_count > 0:
            seo_best_practices.append(f"{descriptive_alt_count} images use descriptive ALT text")
        
        # 计算SEO评分
        seo_score = (alt_quality_score * 0.6 + title_quality_score * 0.4)
        
        return {
            "seo_score": round(seo_score, 1),
            "alt_text_quality": alt_quality_score,
            "title_text_quality": title_quality_score,
            "seo_issues": seo_issues,
            "seo_best_practices": seo_best_practices,
            "missing_alt_count": len(missing_alt_images),
            "descriptive_alt_count": descriptive_alt_count
        }
    
    def _analyze_alt_text_quality(self, images: List[Dict[str, Any]]) -> float:
        """分析ALT文本质量"""
        if not images:
            return 0
        
        # 过滤掉装饰性图片
        content_images = [img for img in images if not img["is_decorative"]]
        
        if not content_images:
            return 100  # 如果都是装饰性图片，给满分
        
        # 计算有ALT属性的图片比例
        has_alt_count = sum(1 for img in content_images if img["has_alt"])
        alt_ratio = has_alt_count / len(content_images)
        
        # 计算描述性ALT文本的比例
        descriptive_count = sum(1 for img in content_images if img["has_alt"] and len(img["alt"]) >= 5)
        descriptive_ratio = descriptive_count / len(content_images) if content_images else 0
        
        # 综合评分
        score = alt_ratio * 60 + descriptive_ratio * 40
        return score
    
    def _analyze_title_text_quality(self, images: List[Dict[str, Any]]) -> float:
        """分析TITLE文本质量"""
        if not images:
            return 0
        
        # 计算有TITLE属性的图片比例
        has_title_count = sum(1 for img in images if img["has_title"])
        title_ratio = has_title_count / len(images)
        
        # 计算描述性TITLE文本的比例
        descriptive_count = sum(1 for img in images if img["has_title"] and len(img["title"]) >= 5)
        descriptive_ratio = descriptive_count / len(images) if images else 0
        
        # 综合评分
        score = title_ratio * 60 + descriptive_ratio * 40
        return score
    
    def _calculate_overall_score(self, optimization_metrics: Dict[str, Any], seo_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """计算综合评分"""
        # 权重分配
        optimization_weight = 0.6
        seo_weight = 0.4
        
        overall_score = (
            optimization_metrics["optimization_score"] * optimization_weight +
            seo_metrics["seo_score"] * seo_weight
        )
        
        return {
            "score": round(overall_score, 1),
            "grade": self._get_score_grade(overall_score),
            "color": self._get_score_color(overall_score),
            "breakdown": {
                "optimization": round(optimization_metrics["optimization_score"], 1),
                "seo": round(seo_metrics["seo_score"], 1)
            }
        }
    
    def _get_score_grade(self, score: float) -> str:
        """获取评分等级"""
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
    
    def _generate_recommendations(self, optimization_metrics: Dict[str, Any], seo_metrics: Dict[str, Any], overall_score: Dict[str, Any]) -> List[str]:
        """Generate recommendations"""
        recommendations = []
        
        # 基于优化指标的建议
        if optimization_metrics["modern_format_ratio"] < 0.5:
            recommendations.append("Low adoption of modern image formats — consider WebP or AVIF")
        
        if optimization_metrics["responsive_ratio"] < 0.3:
            recommendations.append("Low adoption of responsive images — add srcset and sizes")
        
        if optimization_metrics["dimension_issues"]:
            recommendations.extend(optimization_metrics["dimension_issues"][:3])
        
        # 基于SEO指标的建议
        if seo_metrics["missing_alt_count"] > 0:
            recommendations.append(f"Add descriptive ALT text to {seo_metrics['missing_alt_count']} non-decorative images")
        
        if seo_metrics["descriptive_alt_count"] < optimization_metrics["total_images"] * 0.7:
            recommendations.append("Add descriptive ALT text (at least 5 characters) to more images")
        
        # 通用建议
        recommendations.append("Add width and height to all images to prevent layout shift")
        recommendations.append("Use loading='lazy' for image lazy loading")
        recommendations.append("Consider the picture element to serve multiple formats")
        
        # 基于评分的建议
        if overall_score["score"] < 60:
            recommendations.append("Image optimization is poor — needs a full overhaul")
        elif overall_score["score"] < 80:
            recommendations.append("Image optimization needs improvement — apply the suggestions above")
        
        return recommendations[:15]  # 限制建议数量
    
    def _generate_summary(self, images: List[Dict[str, Any]], overall_score: Dict[str, Any]) -> str:
        """生成分析摘要"""
        total_images = len(images)
        content_images = sum(1 for img in images if not img["is_decorative"])
        decorative_images = sum(1 for img in images if img["is_decorative"])
        
        summary = f"Page contains {total_images} images, "
        summary += f"Includes {content_images} content images and {decorative_images} decorative images."
        summary += f"Overall image optimization score: {overall_score['score']}/100, grade {overall_score['grade']}."
        
        if overall_score["score"] >= 80:
            summary += "Image optimization is good, helping page performance and user experience."
        elif overall_score["score"] >= 60:
            summary += "Image optimization needs improvement — apply the suggestions above."
        else:
            summary += "Image optimization is poor — prioritize fixes to improve page quality."
        
        return summary

# 插件入口点
def create_plugin():
    """Create plugin instance"""
    return ImageOptimizationAnalyzer()


if __name__ == "__main__":
    import sys
    import json
    
    # 创建插件实例
    plugin = create_plugin()
    
    # 测试HTML内容
    test_html = """
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <title>图片优化测试页面</title>
    </head>
    <body>
        <h1>图片优化测试</h1>
        <img src="/images/large-image.jpg" alt="大图片" width="800" height="600">
        <img src="/images/small-image.png" alt="小图片" width="200" height="150">
        <img src="/images/optimized-image.webp" alt="优化图片" width="400" height="300">
    </body>
    </html>
    """
    
    # 获取命令行参数或使用默认值
    if len(sys.argv) > 1:
        # 从命令行参数获取URL
        test_url = sys.argv[1]
    else:
        # 使用默认测试URL
        test_url = "https://www.w3schools.com"
    
    # 执行图片优化分析
    print(f"Running image optimization analysis...")
    print(f"Analyzing URL: {test_url}")
    _host_html = sys.argv[2] if len(sys.argv) > 2 else ""
    if _host_html:
        test_html = _host_html
    result = plugin.analyze_image_optimization(test_html, test_url)
    
    # 输出结果
    print("\n=== Image Optimization Analysis Results ===")
    _overall = result.get('overall_score', {})
    _score = _overall.get('score', 0) if isinstance(_overall, dict) else _overall
    print(f"Overall score: {_score:.1f}/100")
    print(f"Summary: {result.get('analysis_summary', '')}")
    
    print("\n=== Image Statistics ===")
    print(f"Total images: {result.get('total_images', 0)}")
    for stat_name, stat_value in (result.get('optimization_metrics', {}) or {}).items():
        print(f"{stat_name}: {stat_value}")
    
    print("\n=== Detailed Analysis ===")
    for stat_name, stat_value in (result.get('seo_metrics', {}) or {}).items():
        print(f"{stat_name}: {stat_value}")
    
    print("\n=== Recommendations ===")
    for i, recommendation in enumerate(result['recommendations'], 1):
        print(f"{i}. {recommendation}")
    
    print("\nImage optimization analysis complete.")
    print(f"Version: {plugin.version}")
    print(f"Description: {plugin.description}")
    print(f"Author: {plugin.author}")
    
    # 测试分析功能
    test_html = """
    <html>
    <head><title>测试页面</title></head>
    <body>
        <h1>测试页面</h1>
        <p>这是一个用于测试Image Optimization Analyzer的页面。</p>
        
        <img src="/images/hero.jpg" alt="主要产品展示图" title="产品展示" width="800" height="600" loading="lazy" />
        <img src="/images/icon.png" alt="" width="32" height="32" />
        <img src="/images/banner.webp" alt="促销横幅" width="1200" height="300" />
        <img src="/images/logo.svg" alt="公司标志" width="200" height="80" />
        <img src="/images/photo.jpg" width="400" height="300" />
        
        <picture>
            <source srcset="/images/hero.webp" type="image/webp">
            <img src="/images/hero.jpg" alt="响应式图片" width="800" height="600">
        </picture>
    </body>
    </html>
    """
    
    test_url = "https://www.w3schools.com"
    
    result = plugin.analyze_image_optimization(test_html, test_url)
    print("\nTest results:")
    print(json.dumps(result, ensure_ascii=False, indent=2))
