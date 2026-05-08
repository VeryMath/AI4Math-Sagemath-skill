# SageMath Skill

SageMath代码编写指南，使用sagemath时优先调用。

## 功能

- 提供SageMath安装指南
- 展示基本用法和常见数学任务示例
- 检查SageMath安装状态
- 在用户提到SageMath或数学计算时优先调用

## 使用方法

### 作为Claude Code技能

1. 将本目录复制到你的Claude Code技能目录：
   ```bash
   cp -r sagemath-skill ~/.claude/skills/
   ```

2. 重启Claude Code或重新加载技能

3. 使用方式：
   - 命令: `!sagemath`
   - 关键词: 当对话中提到 "sage", "sagemath", "数学", "符号计算" 等关键词时自动触发

### 直接使用Python脚本

```bash
# 检查SageMath安装状态
python guide.py check

# 查看安装指南
python guide.py install

# 查看基本用法
python guide.py basic

# 查看示例
python guide.py examples

# 查看完整指南
python guide.py
```

## 技能配置

在 `skill.json` 中可以配置：

```json
{
  "configuration": {
    "sagemath_installed": {
      "type": "boolean",
      "default": false,
      "description": "是否已安装SageMath"
    }
  }
}
```

## 触发条件

- **命令触发**: `!sagemath`
- **关键词触发**: "sage", "sagemath", "数学", "符号计算", "微积分", "线性代数", "数论", "方程"
- **优先级**: 高（优先调用）

## 依赖

- Python >= 3.8
- SageMath（可选，脚本会检查是否已安装）

## 许可证

MIT