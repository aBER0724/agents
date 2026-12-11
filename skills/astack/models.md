# 模型偏好

每个角色按顺序用: 第一个是主模型, 报错后依次换下一个. 括号里是推理强度.

| 角色 | 主模型 | 备用 1 | 备用 2 |
|---|---|---|---|
| dev | deepseek-v4.1-flash (max) | glm-5.3-flash (max) | gpt-6.1-terra (max) |
| reviewer | gpt-6.2-sol (high) | gpt-6.1-sol (high) | |
| writer | gemini-4-neon (high) | gpt-6-astra (high) | |
