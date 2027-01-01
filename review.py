"""按技能查找原文，再检查同一分句中是否写明个人职责。"""

import re

SKILLS = {
    "FastAPI": r"FastAPI", "Python": r"Python", "React": r"React(?:\.js)?",
    "TypeScript": r"TypeScript|TS", "JavaScript": r"JavaScript|JS",
    "Vue": r"Vue(?:\.js)?", "Node.js": r"Node\.?js", "Django": r"Django",
    "Git": r"Git", "Docker": r"Docker", "SQL": r"SQL", "MySQL": r"MySQL",
    "Redis": r"Redis", "LangChain": r"LangChain", "RAG": r"RAG|检索增强生成",
}
ACTION = re.compile(r"开发|实现|搭建|编写|构建|设计|部署|维护|优化|集成|重构|封装|接入")
UNCERTAIN = re.compile(r"未|没有|不会|不负责|计划|打算|学习中|了解|团队|同事|他人|由.+负责")
SPLIT = re.compile(r"[，,。；;！？\n]|但是|但我")


def evidence_level(sentence: str, skill: re.Pattern) -> int:
    for clause in SPLIT.split(sentence):
        if not skill.search(clause) or UNCERTAIN.search(clause):
            continue
        if re.search(r"项目|公司|小组", clause) and not re.search(r"我|负责|独立", clause):
            continue
        if ACTION.search(clause):
            return 2
    return 1


def analyze(job: str, resume: str) -> list[dict]:
    requirements = [s.strip() for s in re.split(r"[。；;！？\n]", job) if s.strip()]
    sentences = [s.strip() for s in re.findall(r"[^。；;！？\n]+[。；;！？]?", resume) if s.strip()]
    results = []
    for name, pattern in SKILLS.items():
        skill = re.compile(rf"(?<![a-z0-9])(?:{pattern})(?![a-z0-9])", re.I)
        requirement = next((line for line in requirements if skill.search(line)), None)
        if not requirement:
            continue
        matches = [s for s in sentences if skill.search(s)]
        quote = max(matches, key=lambda s: evidence_level(s, skill), default="")
        if not quote and name == "FastAPI":
            quote = next((s for s in sentences if re.search("Python", s, re.I)), "")
        if quote and skill.search(quote) and evidence_level(quote, skill) == 2:
            status = "有相关项目经历"
            advice = "面试时可以结合这段经历说明个人职责、技术选择和实际效果。"
        else:
            status = "证据不足"
            advice = f"简历中未找到本人使用 {name} 完成相关任务的明确描述。做过的话，请补充具体任务和成果。"
            if name == "FastAPI":
                advice += "如果还没做过，可以练习用 FastAPI 开发一个接收问题并返回 JSON 的接口。"
        results.append(dict(skill=name, requirement=requirement, evidence=quote,
                            status=status, advice=advice))
    return results
