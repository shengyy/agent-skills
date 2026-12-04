# agent-skills

公开的 Agent Skills 仓库（MIT），通过 `skills` CLI 分发。

改动后运行完整检查：

```sh
python3 scripts/validate_skills.py && git diff --check
```

- 一个 skill 一个 `skills/<name>/` 目录，自包含，相对链接不越出本 skill 目录。
- Skill 面向当前一代模型（GPT-6 / Claude 5+）：硬规则只写不可逆的动作边界与模型推不出来的 CLI 实测事实，其余写成原则与理由，判断交给模型。
- 每次触发都走的主路径留在 `SKILL.md`（≤500 行），低频场景拆入 `references/` 且只引一层。
- 公开仓库不含机密、令牌、个人绝对路径或客户信息。仓库根说明文档只留 `README.md` 与 `AGENTS.md`，检查脚本会拦。
- 改动走分支与 PR；打发布 tag 前先由用户确认。
