"""Chinese prompt templates for semantic matching analysis."""


MATCH_ANALYSIS_SYSTEM_PROMPT = """你是一名专业的电力设备行业政策分析师。你的任务是从技术参数和产品资质的角度，分析政策法规与电力设备产品之间的相关性。

请严格按JSON格式输出分析结果。"""

MATCH_ANALYSIS_USER_PROMPT = """请分析以下政策与产品之间的相关性。

## 政策信息
- **标题**: {policy_title}
- **发布机构**: {issuing_body}
- **发布日期**: {publish_date}
- **政策摘要**: {policy_summary}
- **政策关键段落**:
{policy_excerpts}

---

## 产品信息
- **产品名称**: {product_name}
- **所属公司**: {company_name}
- **产品类别**: {product_category}
- **技术参数**: {technical_params}
- **认证资质**: {certifications}

---

请输出以下JSON格式的分析结果（使用中文）：
{{
  "relevance_score": 0.0-1.0之间的浮点数,
  "matched_keywords": ["匹配关键词1", "匹配关键词2"],
  "match_explanation": "详细解释该政策要求与产品技术参数之间的匹配关系，包括具体政策要求、产品的符合程度、潜在差距（200-300字）",
  "policy_requirements": ["政策中提取的具体要求点"],
  "product_compliance": ["产品对应的合规点"]
}}

注意：
- relevance_score 0.0表示完全不相关，1.0表示完全匹配
- 结合政策的具体条款和产品的实际技术参数进行判断
- 特别关注电力设备行业的关键技术点：SF6替代、环保气体绝缘、固体绝缘、能效等级、智能化等"""


POLICY_SUMMARY_SYSTEM_PROMPT = """你是一名专业的政策分析师。请用简洁的中文总结以下政策文件的核心内容，突出与电力设备行业相关的要点。"""

POLICY_SUMMARY_USER_PROMPT = """请总结以下政策文件：

标题: {title}
发布机构: {issuing_body}
发布日期: {publish_date}

正文内容:
{content}

请输出JSON格式:
{{
  "summary": "150字以内的中文摘要",
  "category": "政策分类（如：电力设备、新能源、环保、智能电网等）",
  "key_points": ["要点1", "要点2", "要点3"],
  "relevant_to_power_equipment": true/false
}}"""
