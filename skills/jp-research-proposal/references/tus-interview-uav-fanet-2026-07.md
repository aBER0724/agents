# Tokyo University of Science interview quick-repair notes (2026-07)

## Context

User needed a last-night interview script for 東京理科大学 創域理工学研究科 情報計算科学専攻 after a weak written exam. Initial generic script was inadequate because it omitted the actual research plan and did not personalize the answer.

The useful source was an uploaded PDF research plan, not Obsidian/WebDAV (which was down). Extract the PDF first and base the interview script on it.

## Research plan core

Title:

```text
高移動FANETにおけるブラックホール攻撃対策の誤検知抑制に関する研究計画
```

One-line theme in Japanese:

```text
高移動FANETでは、攻撃がなくても移動やリンク切断によってパケットロスが発生するため、ブラックホール攻撃対策が正常ノードを誤ってブラックリスト化する問題に注目する。
```

Five sentences the user can memorize:

```text
1. 私の研究テーマは、高移動 FANET におけるブラックホール攻撃対策の誤検知抑制です。
2. FANET では、攻撃がなくても移動やリンク切断によってパケットロスが発生します。
3. そのため、観測された損失をそのまま攻撃の証拠にすると、正常ノードを誤ってブラックリスト化する可能性があります。
4. 本研究では、攻撃なし条件で物理リンク起因損失の上限を推定し、それを超える残差的損失を評価します。
5. 検出率だけでなく、正常通信を壊さないかを示す FPR を重視します。
```

## Interview script structure that worked

For urgent Japanese grad-school interview prep, produce a direct script, not a generic checklist:

1. 入室第一句
2. 30秒自我介绍
3. 志望理由（why this 専攻, not generic school prestige）
4. 研究テーマを1分で説明
5. 一句话版（for interruptions）
6. 研究背景
7. 提案方法
8. 公式/評価指標 explanation
9. 評価方法
10. 研究範囲（explicitly narrow scope）
11. 新規性
12. Why FANET/UAV, why AODV
13. Two-year plan
14. Written-exam damage-control answer
15. Frequent Q&A
16. 逆質問
17. 5-sentence emergency memorization block

## Important answers

### Written exam did not go well

Use accountability, not excuses. Do not volunteer “watch stopped” unless asked.

```text
本日の筆記試験では、時間配分がうまくできませんでした。前半の問題に時間をかけすぎてしまい、後半で解ける可能性のある問題に十分取り組めませんでした。知識だけでなく、限られた時間の中で解答を組み立てる力が不足していたと反省しています。

ただ、分からなかった部分を曖昧にせず、試験後に復習し、特に基礎数学、確率統計、アルゴリズムの部分について理解を補いたいと考えています。大学院で研究を進める上でも、基礎を正確に使える力が重要だと感じています。
```

### Scope control

This theme can sound too broad. The user must proactively narrow it:

```text
本研究は、UAV ハードウェアや飛行制御、実機飛行実験を主対象にはしません。対象は、FANET/AODV のルーティングと、ブラックホール攻撃対策の評価です。
```

### Newness

Do not claim “new black-hole detection algorithm from scratch.” The defensible newness is evaluation framing:

```text
本研究の新規性は、ブラックホール攻撃検出そのものをまったく新しく作る点ではありません。高移動 FANET において、攻撃なしでも発生するリンク切断や無線品質低下を考慮し、誤検知率を主要な評価対象に置く点です。
```

## Pitfalls

- Do not invent a 志望教授 name when cache/vault lacks it. Use `貴専攻` / `関連研究室` until the user provides a professor.
- If Obsidian/WebDAV is down, do not stall. Use uploaded PDFs, local cache, fact_store, and available memory.
- If the user says the written exam was weak, the script must include damage-control wording.
- If the user asks “do you have cache?”, explicitly separate what is actually cached from what is unavailable. Do not imply Obsidian access if WebDAV is down.
