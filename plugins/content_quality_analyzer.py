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
内容质量分析器
分析网页内容的可读性、结构性和质量
"""

import re
import json
from typing import Dict, List, Any
from collections import Counter


class ContentQualityAnalyzer:
    """内容质量分析器"""
    
    def __init__(self):
        self.name = "内容质量分析器"
        self.version = "1.0.0"
        self.description = "分析网页内容的可读性、结构性和质量"
        self.author = "SeoTools Team"
    
    def analyze_content_quality(self, html_content: str, url: str = "") -> Dict[str, Any]:
        """分析网页内容质量"""
        try:
            text_content = self._extract_text_content(html_content)
            
            heading_analysis = self._analyze_headings(html_content)
            text_analysis = self._analyze_text_content(text_content)
            structure_analysis = self._analyze_content_structure(html_content)
            readability_analysis = self._analyze_readability(text_content)
            completeness_analysis = self._analyze_completeness(html_content, text_content)
            
            scores = [heading_analysis['score'], text_analysis['score'],
                     structure_analysis['score'], readability_analysis['score'],
                     completeness_analysis['score']]
            overall_score = sum(scores) / len(scores)
            
            recommendations = self._generate_recommendations(
                heading_analysis, text_analysis, structure_analysis,
                readability_analysis, completeness_analysis
            )
            
            return {
                "success": True,
                "overall_score": round(overall_score, 1),
                "grade": self._get_grade(overall_score),
                "heading_structure": heading_analysis,
                "text_content": text_analysis,
                "content_structure": structure_analysis,
                "readability": readability_analysis,
                "completeness": completeness_analysis,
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
    
    def _extract_text_content(self, html_content: str) -> str:
        """提取纯文本内容"""
        text = re.sub(r'<[^>]+>', ' ', html_content)
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def _analyze_headings(self, html_content: str) -> Dict[str, Any]:
        """分析标题结构"""
        heading_patterns = {
            'h1': r'<h1[^>]*>(.*?)</h1>',
            'h2': r'<h2[^>]*>(.*?)</h2>',
            'h3': r'<h3[^>]*>(.*?)</h3>',
            'h4': r'<h4[^>]*>(.*?)</h4>',
            'h5': r'<h5[^>]*>(.*?)</h5>',
            'h6': r'<h6[^>]*>(.*?)</h6>'
        }
        
        headings = {}
        total_headings = 0
        
        for level, pattern in heading_patterns.items():
            matches = re.findall(pattern, html_content, re.IGNORECASE | re.DOTALL)
            headings[level] = matches
            total_headings += len(matches)
        
        score = 0
        details = []
        
        if len(headings['h1']) == 1:
            score += 30
            details.append("[OK] H1标签数量正确（1个）")
        elif len(headings['h1']) == 0:
            details.append("[ERROR] 缺少H1标签")
        else:
            score += 10
            details.append(f"[WARNING] H1标签过多（{len(headings['h1'])}个）")
        
        if headings['h1'] and headings['h2']:
            score += 25
            details.append("[OK] 标题层次结构完整")
        elif headings['h1']:
            score += 15
            details.append("[OK] 有H1标签")
        
        for level, level_headings in headings.items():
            if level_headings:
                avg_length = sum(len(h.strip()) for h in level_headings) / len(level_headings)
                if 10 <= avg_length <= 60:
                    score += 10
                    details.append(f"[OK] {level.upper()}标题长度适中")
        
        if total_headings > 0:
            score += 25
            details.append(f"[OK] 标题数量合理（{total_headings}个）")
        
        return {
            "score": min(100, score),
            "status": "良好" if score >= 80 else "一般" if score >= 60 else "较差",
            "details": details,
            "importance": "高",
            "headings_count": total_headings,
            "heading_distribution": {k: len(v) for k, v in headings.items()}
        }
    
    def _analyze_text_content(self, text_content: str) -> Dict[str, Any]:
        """分析文本内容"""
        if not text_content:
            return {"score": 0, "status": "缺失", "details": ["无文本内容"], "importance": "高"}
        
        words = text_content.split()
        sentences = re.split(r'[.!?。！？]+', text_content)
        paragraphs = text_content.split('\n\n')
        
        word_count = len(words)
        sentence_count = len([s for s in sentences if s.strip()])
        paragraph_count = len([p for p in paragraphs if p.strip()])
        
        score = 0
        details = []
        
        if word_count >= 300:
            score += 30
            details.append(f"[OK] 文本内容丰富（{word_count}个单词）")
        elif word_count >= 150:
            score += 20
            details.append(f"[OK] 文本内容适中（{word_count}个单词）")
        else:
            details.append(f"[WARNING] 文本内容较少（{word_count}个单词）")
        
        if sentence_count > 0:
            avg_sentence_length = word_count / sentence_count
            if 10 <= avg_sentence_length <= 25:
                score += 25
                details.append("[OK] 句子长度适中")
            elif avg_sentence_length < 10:
                score += 15
                details.append("[OK] 句子较短，易读")
            else:
                details.append("[WARNING] 句子较长，可能影响可读性")
        
        if paragraph_count >= 3:
            score += 25
            details.append(f"[OK] 段落结构清晰（{paragraph_count}个段落）")
        elif paragraph_count > 0:
            score += 15
            details.append(f"[OK] 有段落分隔（{paragraph_count}个段落）")
        else:
            details.append("[WARNING] 缺少段落分隔")
        
        if word_count > 0:
            common_words = ['的', '是', '在', '有', '和', 'the', 'and', 'or', 'is', 'are', 'in', 'on', 'at']
            keyword_density = sum(1 for word in words if word.lower() in common_words) / word_count
            
            if keyword_density < 0.3:
                score += 20
                details.append("[OK] 关键词密度合理")
            else:
                details.append("[WARNING] 关键词密度可能过高")
        
        return {
            "score": min(100, score),
            "status": "良好" if score >= 80 else "一般" if score >= 60 else "较差",
            "details": details,
            "importance": "高",
            "word_count": word_count,
            "sentence_count": sentence_count,
            "paragraph_count": paragraph_count,
            "avg_sentence_length": round(word_count / sentence_count, 1) if sentence_count > 0 else 0
        }
    
    def _analyze_content_structure(self, html_content: str) -> Dict[str, Any]:
        """分析内容结构"""
        ul_count = len(re.findall(r'<ul[^>]*>', html_content, re.IGNORECASE))
        ol_count = len(re.findall(r'<ol[^>]*>', html_content, re.IGNORECASE))
        table_count = len(re.findall(r'<table[^>]*>', html_content, re.IGNORECASE))
        img_count = len(re.findall(r'<img[^>]*>', html_content, re.IGNORECASE))
        link_count = len(re.findall(r'<a[^>]*href=[^>]*>', html_content, re.IGNORECASE))
        section_count = len(re.findall(r'<section[^>]*>', html_content, re.IGNORECASE))
        article_count = len(re.findall(r'<article[^>]*>', html_content, re.IGNORECASE))
        
        score = 0
        details = []
        
        if ul_count > 0 or ol_count > 0:
            score += 25
            details.append(f"[OK] 使用列表结构（{ul_count}个无序列表，{ol_count}个有序列表）")
        else:
            details.append("[ERROR] 未使用列表结构")
        
        if table_count > 0:
            score += 20
            details.append(f"[OK] 使用表格结构（{table_count}个表格）")
        
        if img_count > 0:
            score += 20
            details.append(f"[OK] 包含图片内容（{img_count}张图片）")
        else:
            details.append("[WARNING] 缺少图片内容")
        
        if link_count > 0:
            score += 15
            details.append(f"[OK] 包含链接（{link_count}个链接）")
        
        semantic_elements = section_count + article_count
        if semantic_elements > 0:
            score += 20
            details.append(f"[OK] 使用语义化标签（{semantic_elements}个）")
        else:
            details.append("[WARNING] 未使用语义化标签")
        
        return {
            "score": score,
            "status": "良好" if score >= 80 else "一般" if score >= 60 else "较差",
            "details": details,
            "importance": "中",
            "lists_count": ul_count + ol_count,
            "table_count": table_count,
            "image_count": img_count,
            "link_count": link_count,
            "semantic_elements": semantic_elements
        }
    
    def _analyze_readability(self, text_content: str) -> Dict[str, Any]:
        """分析可读性"""
        if not text_content:
            return {"score": 0, "status": "缺失", "details": ["无文本内容"], "importance": "中"}
        
        words = text_content.split()
        sentences = re.split(r'[.!?。！？]+', text_content)
        
        word_count = len(words)
        sentence_count = len([s for s in sentences if s.strip()])
        
        if word_count == 0 or sentence_count == 0:
            return {"score": 0, "status": "缺失", "details": ["无法计算可读性"], "importance": "中"}
        
        avg_sentence_length = word_count / sentence_count
        avg_word_length = sum(len(word) for word in words) / word_count if word_count > 0 else 0
        
        score = 0
        details = []
        
        if avg_sentence_length <= 15:
            score += 40
            details.append("[OK] 句子长度适中，易读性高")
        elif avg_sentence_length <= 25:
            score += 30
            details.append("[OK] 句子长度可接受")
        elif avg_sentence_length <= 35:
            score += 20
            details.append("[WARNING] 句子较长，可能影响可读性")
        else:
            details.append("[WARNING] 句子过长，影响可读性")
        
        if avg_word_length <= 5:
            score += 30
            details.append("[OK] 单词长度适中")
        elif avg_word_length <= 7:
            score += 20
            details.append("[OK] 单词长度可接受")
        else:
            details.append("[WARNING] 单词较长，可能影响理解")
        
        if word_count >= 200:
            score += 30
            details.append("[OK] 内容详细，信息丰富")
        elif word_count >= 100:
            score += 20
            details.append("[OK] 内容适中")
        else:
            details.append("[WARNING] 内容较少")
        
        return {
            "score": min(100, score),
            "status": "良好" if score >= 80 else "一般" if score >= 60 else "较差",
            "details": details,
            "importance": "中",
            "avg_sentence_length": round(avg_sentence_length, 1),
            "avg_word_length": round(avg_word_length, 1),
            "readability_level": self._get_readability_level(avg_sentence_length, avg_word_length)
        }
    
    def _analyze_completeness(self, html_content: str, text_content: str) -> Dict[str, Any]:
        """分析内容完整性"""
        title_tag = re.search(r'<title[^>]*>(.*?)</title>', html_content, re.IGNORECASE | re.DOTALL)
        meta_description = re.search(r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']*)["\'][^>]*>', html_content, re.IGNORECASE)
        structured_data = len(re.findall(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>', html_content, re.IGNORECASE))
        
        img_tags = re.findall(r'<img[^>]*>', html_content, re.IGNORECASE)
        img_with_alt = len([img for img in img_tags if 'alt=' in img.lower()])
        
        score = 0
        details = []
        
        if title_tag:
            title_text = title_tag.group(1).strip()
            if len(title_text) >= 10:
                score += 25
                details.append("[OK] 标题标签完整且长度合适")
            else:
                score += 15
                details.append("[OK] 有标题标签，但长度较短")
        else:
            details.append("[ERROR] 缺少标题标签")
        
        if meta_description:
            desc_text = meta_description.group(1).strip()
            if len(desc_text) >= 50:
                score += 25
                details.append("[OK] Meta描述完整且长度合适")
            else:
                score += 15
                details.append("[OK] 有Meta描述，但长度较短")
        else:
            details.append("[ERROR] 缺少Meta描述")
        
        if img_tags:
            alt_ratio = img_with_alt / len(img_tags)
            if alt_ratio >= 0.8:
                score += 25
                details.append(f"[OK] 图片ALT属性完整（{img_with_alt}/{len(img_tags)}）")
            elif alt_ratio >= 0.5:
                score += 15
                details.append(f"[OK] 部分图片有ALT属性（{img_with_alt}/{len(img_tags)}）")
            else:
                details.append(f"[WARNING] 大部分图片缺少ALT属性（{img_with_alt}/{len(img_tags)}）")
        
        if structured_data > 0:
            score += 25
            details.append(f"[OK] 包含结构化数据（{structured_data}个）")
        
        return {
            "score": min(100, score),
            "status": "良好" if score >= 80 else "一般" if score >= 60 else "较差",
            "details": details,
            "importance": "高",
            "has_title": bool(title_tag),
            "has_meta_description": bool(meta_description),
            "img_alt_ratio": round(img_with_alt / len(img_tags), 2) if img_tags else 0,
            "structured_data_count": structured_data
        }
    
    def _get_readability_level(self, avg_sentence_length: float, avg_word_length: float) -> str:
        """获取可读性等级"""
        if avg_sentence_length <= 15 and avg_word_length <= 5:
            return "简单"
        elif avg_sentence_length <= 25 and avg_word_length <= 6:
            return "中等"
        elif avg_sentence_length <= 35 and avg_word_length <= 7:
            return "较难"
        else:
            return "困难"
    
    def _generate_recommendations(self, *analyses) -> List[str]:
        """生成优化建议"""
        recommendations = []
        
        for analysis in analyses:
            if analysis['score'] < 60:
                if 'heading_structure' in str(analysis):
                    recommendations.append("优化标题结构，确保有且仅有一个H1标签，合理使用H2-H6标签")
                elif 'text_content' in str(analysis):
                    recommendations.append("增加文本内容，确保内容详细且有意义")
                elif 'content_structure' in str(analysis):
                    recommendations.append("改善内容结构，使用列表、表格等元素组织内容")
                elif 'readability' in str(analysis):
                    recommendations.append("提高可读性，控制句子长度，使用简单词汇")
                elif 'completeness' in str(analysis):
                    recommendations.append("完善SEO元素，添加标题、描述、ALT属性等")
        
        if not recommendations:
            recommendations.append("内容质量良好，继续保持当前水平")
        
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
            return f"内容质量优秀（{score}分），结构清晰，可读性高"
        elif score >= 60:
            return f"内容质量一般（{score}分），建议进行优化"
        else:
            return f"内容质量较差（{score}分），需要重点改进"


def create_plugin():
    """创建插件实例"""
    return ContentQualityAnalyzer()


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
        <title>内容质量分析测试页面</title>
        <meta name="description" content="这是一个用于测试内容质量分析的页面，包含丰富的文本内容和多媒体元素。">
    </head>
    <body>
        <header>
            <h1>内容质量分析的重要性</h1>
            <nav>
                <ul>
                    <li><a href="/">首页</a></li>
                    <li><a href="/articles">文章</a></li>
                    <li><a href="/about">关于我们</a></li>
                </ul>
            </nav>
        </header>
        
        <main>
            <article>
                <h2>什么是内容质量分析？</h2>
                <p>内容质量分析是评估网页内容质量的重要方法。它可以帮助我们了解内容的可读性、结构性和用户价值。</p>
                
                <h3>内容质量的关键要素</h3>
                <p>高质量的内容应该具备以下特点：</p>
                <ul>
                    <li>结构清晰，层次分明</li>
                    <li>语言流畅，易于理解</li>
                    <li>信息丰富，价值明确</li>
                    <li>格式规范，视觉友好</li>
                </ul>
                
                <h3>内容优化的基本原则</h3>
                <p>在进行内容优化时，我们需要关注以下几个方面：</p>
                <ol>
                    <li>标题的吸引力和准确性</li>
                    <li>段落结构的合理性</li>
                    <li>关键词的合理分布</li>
                    <li>多媒体元素的适当使用</li>
                </ol>
                
                <blockquote>
                    <p>"好的内容不仅要信息准确，更要能够吸引读者，提供价值。"</p>
                </blockquote>
                
                <h3>总结</h3>
                <p>内容质量分析是SEO优化的重要组成部分。通过系统性的分析和优化，我们可以显著提升网站的整体表现。</p>
            </article>
        </main>
        
        <footer>
            <p>&copy; 2024 内容质量测试网站. 保留所有权利.</p>
        </footer>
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
    
    # 执行内容质量分析
    print(f"开始执行内容质量分析...")
    print(f"分析URL: {test_url}")
    _host_html = sys.argv[2] if len(sys.argv) > 2 else ""
    if _host_html:
        test_html = _host_html
    result = plugin.analyze_content_quality(test_html, test_url)
    
    # 输出结果
    print("\n=== 内容质量分析结果 ===")
    print(f"总体评分: {result['overall_score']:.1f}/100")
    print(f"等级: {result['grade']}")
    print(f"概述: {result['summary']}")
    
    print("\n=== 详细分析 ===")
    analysis_types = ['heading_structure', 'text_content', 'content_structure', 'readability', 'completeness']
    for analysis_type in analysis_types:
        if analysis_type in result:
            analysis = result[analysis_type]
            print(f"\n{analysis_type}:")
            print(f"  评分: {analysis.get('score', 0):.1f}/100")
            print(f"  状态: {analysis.get('status', 'N/A')}")
            if analysis.get('details'):
                print(f"  详情: {', '.join(analysis['details'])}")
    
    print("\n=== 优化建议 ===")
    for i, recommendation in enumerate(result['recommendations'], 1):
        print(f"{i}. {recommendation}")
    
    print("\n内容质量分析完成！")
