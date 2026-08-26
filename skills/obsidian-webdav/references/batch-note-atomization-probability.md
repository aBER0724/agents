# Batch Note Atomization: Probability Theory Example

## Before (14 compound notes)
概率的基本概念与公理, 古典概率与组合概率, 条件概率与贝叶斯定理, 条件期望, 离散分布, 连续分布, 连续型随机变量, 期望值与方差, 协方差与相关系数, 联合分布与边缘分布, 独立样本与最大最小值分布, 大数定律与中心极限定理, 矩母函数与特征函数, MOC-概率论

## After (34 atomic notes)

### New atom notes split from compounds:
- 离散分布 → [[二项分布]], [[泊松分布]], [[几何分布]]
- 连续分布 → [[正态分布]], [[指数分布]], [[均匀分布]]
- 条件概率与贝叶斯定理 → [[条件概率]], [[全概率公式]], [[贝叶斯定理]]
- 协方差与相关系数 → [[协方差]], [[相关系数]]
- 大数定律与中心极限定理 → [[大数定律]], [[中心极限定理]]
- 独立样本与最大最小值分布 → [[最大最小值分布]] (formula+examples)

### New standalone concept notes:
- [[随机变量的独立性]] — independence multiplication rules, convolution, function independence
- [[变量变换]] — distribution function method, formula method, Jacobian (1D + 2D)
- [[切比雪夫不等式]] — Markov inequality → Chebyshev → WLLN proof
- [[概率母函数]] — PGF for discrete distributions, vs MGF
- [[条件期望与塔法则]] — tower property, conditional variance decomposition
- [[随机变量与概率分布]] — unified definition of RV, CDF properties

### Original compounds become index pages:
- 离散分布.md → speed-reference table + wikilinks
- 连续分布.md → speed-reference table + wikilinks
- 条件概率与贝叶斯定理.md → speed-reference + wikilinks
- 协方差与相关系数.md → speed-reference + wikilinks
- 大数定律与中心极限定理.md → speed-reference + wikilinks
- 独立样本与最大最小值分布.md → speed-reference + wikilinks
- 条件期望.md → redirect note → [[条件期望与塔法则]]

### Key added content (user requested):
- `P(X₁≤t, X₂≤t) = F₁(t)·F₂(t)` and all independence multiplication rules
- `E[g(X₁)·h(X₂)] = E[g(X₁)]·E[h(X₂)]` (function independence)
- Convolution: `f_{X₁+X₂}(z) = ∫ f₁(x)f₂(z-x)dx`
- MGF multiplication: `M_{X₁+X₂}(t) = M_{X₁}(t)·M_{X₂}(t)`
- Variance of sum/difference with independent variables
- `g(X₁), h(X₂)` independence when X₁,X₂ independent

## Upload method
```python
import http.client, ssl, base64, time, urllib.parse

WEBDAV_HOST = "openlist.aberrrrrrr.space"
cred = base64.b64encode(f"{USER}:{PASS}".encode()).decode()
BASE = "/dav/2-Area/Math/%E6%A6%82%E7%8E%87%E8%AE%BA/"

def upload(name, content):
    data = content.encode('utf-8')
    path = BASE + urllib.parse.quote(name, safe='')
    ctx = ssl.create_default_context()
    conn = http.client.HTTPSConnection(WEBDAV_HOST, 443, context=ctx)
    conn.request("PUT", path, body=data, headers={
        "Authorization": f"Basic {cred}",
        "Content-Type": "text/markdown; charset=utf-8",
        "Content-Length": str(len(data)),
    })
    resp = conn.getresponse(); resp.read()
    print(f"  {name}: {resp.status}")
    conn.close()
    time.sleep(2)  # Rate limit protection
```

## Example callout format (user requirement)
```markdown
> [!example] 例题标题
> 题目内容
> 解答
```
NOT: `**[例题] xxx**` or `**Example:** xxx`
