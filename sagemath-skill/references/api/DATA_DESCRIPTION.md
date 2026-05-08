# SageMath 参考文档数据说明

## 1. 数据范围与来源

- 数据根目录：`output/ref`
- 数据类型：从 SageMath 参考手册 HTML 页面提取出的纯文本
- 当前文件总数：`2732`
- 顶层主题目录数：`83`

该数据集对应 SageMath Reference Manual 的文本化内容，整体保持参考手册的主题组织结构。

## 2. 目录组织规则

## 2.1 顶层目录含义

`output/ref` 下每个顶层目录对应一个参考手册主题，例如：

- `algebras`
- `combinat`
- `modules`
- `rings`
- `plotting`
- `number_fields`

不同主题的数据量差异较大，示例：

- `combinat`：`402` 个文件（组合数学相关文档）
- `categories`：`233` 个文件（范畴系统相关文档）
- `algebras`：`126` 个文件（代数结构相关文档）

## 2.2 路径规则

文本路径遵循以下形式：

- `output/ref/<topic>/<pkg>/.../name.txt`

示例：

- `output/ref/modules/modules/fp_graded/free_module.txt`
- `output/ref/rings/rings/quotient_ring.txt`

说明：`modules/modules/...`、`rings/rings/...` 表示“主题目录 + Python 包命名空间”的组合。

## 3. 文件类型与内容说明

`output/ref` 中主要包含以下几类文件：

1. 主题入口页
   - 文件名：`index.txt`
   - 数量：`78`
   - 内容：该主题的章节概览与目录导航
2. 完整符号索引页
   - 文件名：`genindex-all.txt`
   - 数量：`78`
   - 内容：该主题的单页完整符号/函数索引
3. Python 模块索引页
   - 文件名：`py-modindex.txt`
   - 数量：`76`
   - 内容：模块路径列表（例如 `sage.modules.*`、`sage.rings.*`）
4. 搜索页
   - 文件名：`search.txt`
   - 数量：`79`
   - 内容：搜索页文本，导航性内容较多
5. 主题正文页（核心文档）
   - 文件名示例：`free_module.txt`、`quotient_ring.txt`、`cachefunc.txt`
   - 内容：API、类、函数、模块等参考文档正文
6. 根目录辅助页
   - 文件名：`index-pdf.txt`
   - 数量：`1`
   - 内容：PDF 手册入口说明文本
