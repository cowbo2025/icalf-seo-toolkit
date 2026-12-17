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
Content Quality Analyzer
Analyze content readability, structure and quality
"""

import re
import json
from typing import Dict, List, Any
from collections import Counter


class ContentQualityAnalyzer:
    """Content Quality Analyzer"""
    
    def __init__(self):
        self.name = "Content Quality Analyzer"
        self.version = "1.0.0"
        self.description = "Analyze content readability, structure and quality"
        self.author = "SeoTools Team"
    
    def analyze_content_quality(self, html_content: str, url: str = "") -> Dict[str, Any]:
        """Analyze content quality"""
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
        """Extract plain text"""
        text = re.sub(r'<[^>]+>', ' ', html_content)
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def _analyze_headings(self, html_content: str) -> Dict[str, Any]:
        """Analyze heading structure"""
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
            details.append("[OK] Exactly one H1 tag")
        elif len(headings['h1']) == 0:
            details.append("[ERROR] Missing H1 tag")
        else:
            score += 10
            details.append(f"[WARNING] Too many H1 tags ({len(headings['h1'])})")
        
        if headings['h1'] and headings['h2']:
            score += 25
            details.append("[OK] Heading hierarchy is complete")
        elif headings['h1']:
            score += 15
            details.append("[OK] H1 tag present")
        
        for level, level_headings in headings.items():
            if level_headings:
                avg_length = sum(len(h.strip()) for h in level_headings) / len(level_headings)
                if 10 <= avg_length <= 60:
                    score += 10
                    details.append(f"[OK] {level.upper()} heading length is appropriate")
        
        if total_headings > 0:
            score += 25
            details.append(f"[OK] Reasonable number of headings ({total_headings})")
        
        return {
            "score": min(100, score),
            "status": "Good" if score >= 80 else "Fair" if score >= 60 else "Poor",
            "details": details,
            "importance": "High",
            "headings_count": total_headings,
            "heading_distribution": {k: len(v) for k, v in headings.items()}
        }
    
    def _analyze_text_content(self, text_content: str) -> Dict[str, Any]:
        """Analyze text content"""
        if not text_content:
            return {"score": 0, "status": "Missing", "details": ["No text content"], "importance": "High"}
        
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
            details.append(f"[OK] Rich text content ({word_count} words)")
        elif word_count >= 150:
            score += 20
            details.append(f"[OK] Adequate text content ({word_count} words)")
        else:
            details.append(f"[WARNING] Thin text content ({word_count} words)")
        
        if sentence_count > 0:
            avg_sentence_length = word_count / sentence_count
            if 10 <= avg_sentence_length <= 25:
                score += 25
                details.append("[OK] Sentence length is appropriate")
            elif avg_sentence_length < 10:
                score += 15
                details.append("[OK] Short sentences, easy to read")
            else:
                details.append("[WARNING] Sentence is long and may hurt readability")
        
        if paragraph_count >= 3:
            score += 25
            details.append(f"[OK] Clear paragraph structure ({paragraph_count} paragraphs)")
        elif paragraph_count > 0:
            score += 15
            details.append(f"[OK] Paragraphs are used ({paragraph_count})")
        else:
            details.append("[WARNING] No paragraph separation")
        
        if word_count > 0:
            common_words = ['的', '是', '在', '有', '和', 'the', 'and', 'or', 'is', 'are', 'in', 'on', 'at']
            keyword_density = sum(1 for word in words if word.lower() in common_words) / word_count
            
            if keyword_density < 0.3:
                score += 20
                details.append("[OK] Keyword density is reasonable")
            else:
                details.append("[WARNING] Keyword density may be too high")
        
        return {
            "score": min(100, score),
            "status": "Good" if score >= 80 else "Fair" if score >= 60 else "Poor",
            "details": details,
            "importance": "High",
            "word_count": word_count,
            "sentence_count": sentence_count,
            "paragraph_count": paragraph_count,
            "avg_sentence_length": round(word_count / sentence_count, 1) if sentence_count > 0 else 0
        }
    
    def _analyze_content_structure(self, html_content: str) -> Dict[str, Any]:
        """Analyze content structure"""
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
            details.append(f"[OK] Lists are used ({ul_count} unordered, {ol_count} ordered)")
        else:
            details.append("[ERROR] No list structure")
        
        if table_count > 0:
            score += 20
            details.append(f"[OK] Tables are used ({table_count})")
        
        if img_count > 0:
            score += 20
            details.append(f"[OK] Images included ({img_count})")
        else:
            details.append("[WARNING] No images")
        
        if link_count > 0:
            score += 15
            details.append(f"[OK] Links included ({link_count})")
        
        semantic_elements = section_count + article_count
        if semantic_elements > 0:
            score += 20
            details.append(f"[OK] Semantic elements used ({semantic_elements})")
        else:
            details.append("[WARNING] No semantic elements")
        
        return {
            "score": score,
            "status": "Good" if score >= 80 else "Fair" if score >= 60 else "Poor",
            "details": details,
            "importance": "Medium",
            "lists_count": ul_count + ol_count,
            "table_count": table_count,
            "image_count": img_count,
            "link_count": link_count,
            "semantic_elements": semantic_elements
        }
    
    def _analyze_readability(self, text_content: str) -> Dict[str, Any]:
        """Analyze readability"""
        if not text_content:
            return {"score": 0, "status": "Missing", "details": ["No text content"], "importance": "Medium"}
        
        words = text_content.split()
        sentences = re.split(r'[.!?。！？]+', text_content)
        
        word_count = len(words)
        sentence_count = len([s for s in sentences if s.strip()])
        
        if word_count == 0 or sentence_count == 0:
            return {"score": 0, "status": "Missing", "details": ["Cannot compute readability"], "importance": "Medium"}
        
        avg_sentence_length = word_count / sentence_count
        avg_word_length = sum(len(word) for word in words) / word_count if word_count > 0 else 0
        
        score = 0
        details = []
        
        if avg_sentence_length <= 15:
            score += 40
            details.append("[OK] Good sentence length, high readability")
        elif avg_sentence_length <= 25:
            score += 30
            details.append("[OK] Acceptable sentence length")
        elif avg_sentence_length <= 35:
            score += 20
            details.append("[WARNING] Sentence is long and may hurt readability")
        else:
            details.append("[WARNING] Sentences too long, hurts readability")
        
        if avg_word_length <= 5:
            score += 30
            details.append("[OK] Word length is appropriate")
        elif avg_word_length <= 7:
            score += 20
            details.append("[OK] Acceptable word length")
        else:
            details.append("[WARNING] Words are long, may hurt comprehension")
        
        if word_count >= 200:
            score += 30
            details.append("[OK] Detailed and informative content")
        elif word_count >= 100:
            score += 20
            details.append("[OK] Adequate content")
        else:
            details.append("[WARNING] Thin content")
        
        return {
            "score": min(100, score),
            "status": "Good" if score >= 80 else "Fair" if score >= 60 else "Poor",
            "details": details,
            "importance": "Medium",
            "avg_sentence_length": round(avg_sentence_length, 1),
            "avg_word_length": round(avg_word_length, 1),
            "readability_level": self._get_readability_level(avg_sentence_length, avg_word_length)
        }
    
    def _analyze_completeness(self, html_content: str, text_content: str) -> Dict[str, Any]:
        """Analyze content completeness"""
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
                details.append("[OK] Title tag present with appropriate length")
            else:
                score += 15
                details.append("[OK] Title tag present but short")
        else:
            details.append("[ERROR] Missing title tag")
        
        if meta_description:
            desc_text = meta_description.group(1).strip()
            if len(desc_text) >= 50:
                score += 25
                details.append("[OK] Meta description present with appropriate length")
            else:
                score += 15
                details.append("[OK] Meta description present but short")
        else:
            details.append("[ERROR] Missing meta description")
        
        if img_tags:
            alt_ratio = img_with_alt / len(img_tags)
            if alt_ratio >= 0.8:
                score += 25
                details.append(f"[OK] All images have ALT attributes ({img_with_alt}/{len(img_tags)})")
            elif alt_ratio >= 0.5:
                score += 15
                details.append(f"[OK] Some images have ALT attributes ({img_with_alt}/{len(img_tags)})")
            else:
                details.append(f"[WARNING] Most images lack ALT attributes ({img_with_alt}/{len(img_tags)})")
        
        if structured_data > 0:
            score += 25
            details.append(f"[OK] Structured data present ({structured_data})")
        
        return {
            "score": min(100, score),
            "status": "Good" if score >= 80 else "Fair" if score >= 60 else "Poor",
            "details": details,
            "importance": "High",
            "has_title": bool(title_tag),
            "has_meta_description": bool(meta_description),
            "img_alt_ratio": round(img_with_alt / len(img_tags), 2) if img_tags else 0,
            "structured_data_count": structured_data
        }
    
    def _get_readability_level(self, avg_sentence_length: float, avg_word_length: float) -> str:
        """Get readability grade"""
        if avg_sentence_length <= 15 and avg_word_length <= 5:
            return "Easy"
        elif avg_sentence_length <= 25 and avg_word_length <= 6:
            return "Medium"
        elif avg_sentence_length <= 35 and avg_word_length <= 7:
            return "Hard"
        else:
            return "Very hard"
    
    def _generate_recommendations(self, *analyses) -> List[str]:
        """Generate recommendations"""
        recommendations = []
        
        for analysis in analyses:
            if analysis['score'] < 60:
                if 'heading_structure' in str(analysis):
                    recommendations.append("Improve heading structure: use exactly one H1 and a sensible H2-H6 hierarchy")
                elif 'text_content' in str(analysis):
                    recommendations.append("Add substantive, meaningful text content")
                elif 'content_structure' in str(analysis):
                    recommendations.append("Improve structure with lists and tables")
                elif 'readability' in str(analysis):
                    recommendations.append("Improve readability: shorter sentences, simpler words")
                elif 'completeness' in str(analysis):
                    recommendations.append("Complete SEO elements: title, description, ALT attributes")
        
        if not recommendations:
            recommendations.append("Good content quality — keep it up")
        
        return recommendations
    
    def _get_grade(self, score: float) -> str:
        """Map score to grade"""
        if score >= 90: return "A+"
        elif score >= 80: return "A"
        elif score >= 70: return "B+"
        elif score >= 60: return "B"
        elif score >= 50: return "C"
        elif score >= 40: return "D"
        else: return "F"
    
    def _generate_summary(self, score: float, recommendations: List[str]) -> str:
        """Generate summary"""
        if score >= 80:
            return f"Excellent content quality ({score}/100), clear structure, high readability"
        elif score >= 60:
            return f"Average content quality ({score}/100) — optimization recommended"
        else:
            return f"Poor content quality ({score}/100), needs major improvement"


def create_plugin():
    """Create plugin instance"""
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
    print(f"Running content quality analysis...")
    print(f"Analyzing URL: {test_url}")
    _host_html = sys.argv[2] if len(sys.argv) > 2 else ""
    if _host_html:
        test_html = _host_html
    result = plugin.analyze_content_quality(test_html, test_url)
    
    # 输出结果
    print("\n=== Content Quality Analysis Results ===")
    print(f"Overall score: {result['overall_score']:.1f}/100")
    print(f"Grade: {result['grade']}")
    print(f"Summary: {result['summary']}")
    
    print("\n=== Detailed Analysis ===")
    analysis_types = ['heading_structure', 'text_content', 'content_structure', 'readability', 'completeness']
    for analysis_type in analysis_types:
        if analysis_type in result:
            analysis = result[analysis_type]
            print(f"\n{analysis_type}:")
            print(f"  Score: {analysis.get('score', 0):.1f}/100")
            print(f"  Status: {analysis.get('status', 'N/A')}")
            if analysis.get('details'):
                print(f"  Details: {', '.join(analysis['details'])}")
    
    print("\n=== Recommendations ===")
    for i, recommendation in enumerate(result['recommendations'], 1):
        print(f"{i}. {recommendation}")
    
    print("\nContent quality analysis complete.")
