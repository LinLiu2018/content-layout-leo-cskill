# WeChat Formatter Module
# 微信公众号格式化器

from typing import Dict, Any, List
from ..image_matchers.intelligent_matcher import ImageMatcher
from ..utils.logger import get_logger

logger = get_logger(__name__)


class WeChatFormatter:
    """微信公众号格式化器"""

    def __init__(self, style_config: Dict[str, Any]):
        """
        初始化微信格式化器

        Args:
            style_config: 样式配置
        """
        self.style_config = style_config
        self.image_matcher = ImageMatcher(style_config.get("image_matching_rules", {}))
        self.emoji_library = style_config.get("emoji_library", {})

    def format(self, content: str, style_name: str = "data_driven",
              title: str = None, author: str = None) -> str:
        """
        格式化为微信公众号格式

        Args:
            content: 文章内容
            style_name: 风格名称
            title: 文章标题
            author: 作者名称

        Returns:
            格式化后的HTML内容
        """
        # 获取样式配置
        style = self._get_style(style_name)

        # 解析内容结构
        sections = self._parse_sections(content)

        # 构建HTML
        html_parts = []

        # 添加样式
        html_parts.append(self._generate_css(style))

        # 添加标题
        if title:
            html_parts.append(self._format_title(title, style))

        # 添加元信息
        if author:
            html_parts.append(f'<p class="meta">作者：{author}</p>')

        # 添加开头
        html_parts.append('<section class="content">')

        # 处理每个章节
        for section in sections:
            formatted_section = self._format_section(section, style)
            html_parts.append(formatted_section)

        html_parts.append('</section>')

        # 添加结尾
        html_parts.append(self._format_footer(style))

        return '\n'.join(html_parts)

    def _get_style(self, style_name: str) -> Dict[str, Any]:
        """获取样式配置"""
        styles = self.style_config.get("styles", [])
        for style in styles:
            if style.get("name") == style_name:
                return style
        # 默认返回第一个样式
        return styles[0] if styles else {}

    def _parse_sections(self, content: str) -> List[Dict[str, Any]]:
        """解析内容章节"""
        sections = []
        lines = content.split('\n')
        current_section = {"type": "body", "content": "", "lines": []}

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # 检测标题
            if line.startswith('# '):
                # 保存上一个章节
                if current_section["content"]:
                    sections.append(current_section)
                # 创建新章节
                heading_level = len(line) - len(line.lstrip('#'))
                current_section = {
                    "type": "heading",
                    "level": heading_level,
                    "title": line.lstrip('#').strip(),
                    "content": "",
                    "lines": []
                }
            else:
                current_section["lines"].append(line)
                current_section["content"] += line + '\n'

        if current_section["content"]:
            sections.append(current_section)

        # 智能判断章节类型
        for section in sections:
            section["type"] = self._detect_section_type(section)

        return sections

    def _detect_section_type(self, section: Dict[str, Any]) -> str:
        """检测章节类型"""
        content = section.get("content", "").lower()
        title = section.get("title", "").lower()

        # 基于标题和内容判断类型
        if any(word in title for word in ["开头", "引言", "先看"]):
            return "introduction"
        elif any(word in title for word in ["数据", "分析", "趋势", "统计"]):
            return "data_analysis"
        elif any(word in title for word in ["区域", "宁波", "余姚", "镇海", "奉化"]):
            return "regional_focus"
        elif any(word in title for word in ["建议", "攻略", "怎么", "如何"]):
            return "advice"
        elif any(word in title for word in ["最后", "结语", "总结"]):
            return "conclusion"
        else:
            return "body"

    def _format_section(self, section: Dict[str, Any], style: Dict[str, Any]) -> str:
        """格式化章节"""
        section_type = section.get("type", "body")
        typography = style.get("typography", {})

        if section_type == "heading":
            level = section.get("level", 2)
            title = section.get("title", "")
            heading_style = typography.get("heading", {})

            # 生成HTML
            tag = f"h{level}"
            styles = self._build_css(heading_style)
            return f'<{tag} style="{styles}">{title}</{tag}>'

        elif section_type == "body":
            content = section.get("content", "")
            body_style = typography.get("body", {})

            # 处理段落
            paragraphs = content.split('\n\n')
            formatted_paragraphs = []

            for para in paragraphs:
                para = para.strip()
                if not para:
                    continue

                # 检测是否为高亮内容
                if self._is_highlight(para):
                    highlight_style = typography.get("highlight", {})
                    formatted_paragraphs.append(
                        f'<p style="{self._build_css(highlight_style)}">{para}</p>'
                    )
                else:
                    formatted_paragraphs.append(
                        f'<p style="{self._build_css(body_style)}">{para}</p>'
                    )

            return '\n'.join(formatted_paragraphs)

        return ""

    def _is_highlight(self, text: str) -> bool:
        """判断是否为高亮内容"""
        highlight_indicators = ["**", "我想说的是", "说实话", "数据不会骗人"]
        return any(indicator in text for indicator in highlight_indicators)

    def _format_title(self, title: str, style: Dict[str, Any]) -> str:
        """格式化标题"""
        title_style = style.get("typography", {}).get("title", {})
        styles = self._build_css(title_style)
        return f'<h1 style="{styles}">{title}</h1>'

    def _format_footer(self, style: Dict[str, Any]) -> str:
        """格式化结尾"""
        color_scheme = style.get("color_scheme", {})
        accent_color = color_scheme.get("accent", "#999999")

        return f'''
<div class="footer" style="margin-top: 40px; padding-top: 20px; border-top: 1px solid #e0e0e0;">
    <p style="color: {accent_color}; font-size: 14px; text-align: center;">
        数据来源：国家统计局、宁波市住建委、克尔瑞研究中心
    </p>
    <p style="color: {accent_color}; font-size: 12px; text-align: center;">
        本文仅供参考，不构成投资建议
    </p>
</div>
'''

    def _generate_css(self, style: Dict[str, Any]) -> str:
        """生成CSS样式"""
        typography = style.get("typography", {})
        color_scheme = style.get("color_scheme", {})

        css = f'''
<style>
    body {{
        font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
        max-width: 677px;
        margin: 0 auto;
        padding: 20px;
        color: {typography.get("body", {}).get("color", "#333333")};
        line-height: {typography.get("body", {}).get("line_height", "1.8")};
    }}

    .content {{
        margin: 20px 0;
    }}

    img {{
        max-width: 100%;
        height: auto;
        display: block;
        margin: 15px 0;
        border-radius: 4px;
    }}

    .meta {{
        color: #999999;
        font-size: 14px;
        margin: 10px 0;
    }}
</style>
'''
        return css

    def _build_css(self, style_dict: Dict[str, Any]) -> str:
        """构建CSS字符串"""
        css_parts = []
        for key, value in style_dict.items():
            if key == "font_size":
                css_parts.append(f"font-size: {value}")
            elif key == "font_weight":
                css_parts.append(f"font-weight: {value}")
            elif key == "color":
                css_parts.append(f"color: {value}")
            elif key == "line_height":
                css_parts.append(f"line-height: {value}")
            elif key == "background":
                css_parts.append(f"background: {value}")
            elif key == "padding":
                css_parts.append(f"padding: {value}")
            elif key == "margin":
                css_parts.append(f"margin: {value}")
            elif key == "border_radius":
                css_parts.append(f"border-radius: {value}")
            elif key == "text_align":
                css_parts.append(f"text-align: {value}")
            else:
                # 处理驼峰命名
                css_key = key.replace('_', '-')
                css_parts.append(f"{css_key}: {value}")

        return '; '.join(css_parts)
