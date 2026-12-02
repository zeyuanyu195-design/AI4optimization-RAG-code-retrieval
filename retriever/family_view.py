"""One shared model-family rendering contract for queries and corpus records.

This is a conservative text adapter, not a symbolic equivalence engine. Scalar
models remain scalar. Formula direction, index scope and coupling are retained.
"""
import re
import unicodedata

FIELDS = ('sets', 'parameters', 'variables', 'objective', 'constraints')
GRANULARITY_VERSION = 'business-families-v4.1'
GRANULARITY_CONTRACT = '''Use model-level families, not instantiated rows:
sets: one business entity/index set or relation per item, with its role;
parameters: one scalar/vector/matrix parameter family per item, symbol, indexed business meaning and units when stated; omit long value tables from retrieval text;
variables: one decision variable family per item, symbol, index scope, business decision and justified domain; keep independent domain assumptions separate;
objective: direction and complete business objective, optionally a compact formula;
constraints: one constraint family or inseparable coupled mechanism per item, business meaning plus a compact indexed relation when justified. Preserve signs, time links, activation, shared resources, logical conditions and boundary cases.
Do not expand a family into each facility, arc, product or time-step instance. Do not force unrelated scalar decisions or different mechanisms into one generic family. There is no minimum number of constraints. Do not invent values, sets, domains, equalities or mechanisms. Use concise English with meaningful symbols. No answer, optimum, solver results, code or derivation narrative belongs in the retrieval representation.'''

TRANSLATIONS = {
    '最小化最大完工时间。':'Minimize makespan.', '最小化使用原卷数。':'Minimize stock rolls used.',
    '最小化安排的护士总人数。':'Minimize total scheduled nurses.', '最大化可组装成品数量。':'Maximize complete assembled products.',
    '最大化预计年收益':'Maximize expected annual revenue', '匹配':'matching', '共同':'common',
    '作业内先后':'Within-job precedence', '同机不重叠':'Same-machine non-overlap', '完工界':'Completion bounds',
    '工厂供给':'Factory supply', '客户需求':'Customer demand', '仓库流量守恒':'Warehouse flow conservation',
    '仓库吞吐量':'Warehouse throughput', '所有允许弧上的':'on all allowed arcs', '需求满足':'Demand satisfaction',
    '覆盖需求':'Coverage requirements', '人数非负且为整数':'Nonnegative integer headcounts',
    '工时容量':'Working-hour capacity', '配套产出':'Joint component output', '所有变量非负连续。':'All variables nonnegative continuous.',
    '变量界与二元域见':'Variable bounds and binary domains in', '变量二元域见':'Binary domains in',
    '列表参数在代码中用':'List parameters are indexed in code using', '访问。':'access.',
    '医疗包单位':'medical kit units', '对应资源单位':'corresponding resource units',
    '与原卷宽度一致的长度单位':'length units consistent with stock width',
    '与需求宽度一致的长度单位':'length units consistent with demanded width',
    '各作业占用各可再生资源的数量':'Renewable resource use by each job',
    '各类可再生资源每时段容量':'Per-period capacity of each renewable resource',
    '作业工期':'Job duration', '离散时间单位':'discrete time units', '棋盘边长及皇后数量':'Chessboard side length and number of queens',
    '个格':'cells', '个皇后':'queens', '时间单位':'time units', '立方米':'cubic meters',
    '作业先后关系有向边':'Directed job-precedence edges',
    '其中':'where', '否则':'otherwise', '缺省':'default', '字符':'character', '变量域':'Variable domains',
    '位置':'positions', '要求':'requires', '若':'if', '令':'let', '键':'keys', '值':'values', '见':'see',
    '件':'items', '元':'yuan', '周':'weeks',
    '变量的整数/二元限制及上下界见 Variables，同属可行域。': '',
    'Variable bounds and integrality in Variables are part of the feasible region.': '',
    '索引范围': 'Index scope', '取值域': 'Domain', '索引': 'Indices',
    '数量/投入量': 'Activity quantity', '是否选择': 'Whether selected',
    '同时启动': 'Simultaneous activation', '子集预算': 'Subset budget',
    '总预算': 'Total budget', '依赖': 'Implication',
    '各工厂生产容量': 'Production capacity of each factory',
    '每单位产品生产成本': 'Production cost per product unit',
    '每单位产品售价': 'Selling price per product unit',
    '各产品市场销售上限': 'Market sales upper limit for each product',
    '货币单位/产品单位': 'currency per product unit', '产品单位': 'product units',
    '货币单位': 'currency units', '万美元/年': 'ten thousand USD per year',
    '万美元': 'ten thousand USD', '各项目启动成本': 'Activation cost for each program',
    '各项目预计年收益': 'Expected annual revenue per program',
    '启动成本总预算': 'Total activation budget',
    'A/C/D项目启动成本合计上限': 'Combined activation budget for programs A, C and D',
    '的配置/采购数量': ' allocation/purchase quantity', '单位为原题的': 'in original units of ',
    '取非负整数': 'nonnegative integer', '按整单位安排。': 'whole units.',
    '取非负连续量': 'nonnegative continuous quantity',
    '保留当前模型允许的部分单位。': 'fractional units allowed by the source model.',
    '最大化收益/利润': 'Maximize revenue/profit', '最小化总成本': 'Minimize total cost',
    '的投资金额': ' investment amount', '的种植面积': ' cultivation area',
    'ℝ': 'real', 'ℤ': 'integer',
}


def family_text(text, field):
    if field not in FIELDS or not isinstance(text, str):
        raise ValueError('Invalid family text')
    for old, new in sorted(TRANSLATIONS.items(), key=lambda pair: -len(pair[0])):
        text = text.replace(old, new)
    # Mathematical operators survive formatting cleanup. Never remove '*' (product).
    text = unicodedata.normalize('NFKC', text).replace('**', '').replace('`', '')
    text = re.sub(r'(?m)^\s*#{1,6}\s*', '', text)
    text = re.sub(r'(?m)^\s*(?:\d+\.\s+|[-•]\s+)', '', text)
    text = re.sub(r'(?im)^\s*Please think step by step\.?\s*$', '', text)
    if field == 'parameters':
        # Explicit storage annotations, never algebraic RHS expressions.
        text = re.sub(r';\s*value\s*=.*?(?=;\s*unit:|\n\n|$)', '', text, flags=re.I | re.S)
        text = re.sub(r'(?im)^\s*(?:Value|Data):[^\n]*', '', text)
        # Numeric array payloads add no parameter-family information. Symbolic sets
        # and sparse/topological relations are retained.
        text = re.sub(r'\[(?:\s*[-+]?\d+(?:\.\d+)?\s*,){2,}\s*[-+]?\d+(?:\.\d+)?\s*\]', '[instance values]', text)
    return ' '.join(text.split()).strip()


def render_families(items):
    if set(items) != set(FIELDS):
        raise ValueError('Expected exactly five family lists')
    result = {}
    for field in FIELDS:
        texts = [family_text(x['text'] if isinstance(x, dict) else x, field) for x in items[field]]
        result[field] = '\n'.join(dict.fromkeys(t for t in texts if t))
    return result


def split_blocks(text):
    """Do not split quantified formulas at semicolons or LaTeX continuation lines."""
    return [x.strip() for x in re.split(r'\n\s*\n|\n(?=\s*\d+\.\s)', text) if x.strip()]
