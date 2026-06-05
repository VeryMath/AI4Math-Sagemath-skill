# SageMath 安装参考

本文档是兜底安装参考。实际使用流程以 `SKILL.md` 为准。

## 支持的安装路线

- macOS：推荐通过 Miniconda 提供 conda，然后使用 conda-forge 安装 SageMath。若用户明确偏好二进制应用，也可以使用签名 macOS App 版本，前提是它能提供 `/usr/local/bin/sage`。
- Linux：推荐通过 Miniconda 提供 conda，然后使用 conda-forge 安装 SageMath。发行版包管理器中的 SageMath 可能偏旧，只有用户明确要求时才优先使用。
- Windows：不要尝试原生 Windows SageMath。应使用 WSL/Ubuntu，然后在 WSL 内按 Linux 的 conda-forge 路线安装。

安装前，如果可以联网，应先核对官方最新说明：

- https://doc.sagemath.org/html/en/installation/conda.html
- https://www.anaconda.com/docs/getting-started/miniconda/install/mac-cli-install
- https://www.anaconda.com/docs/getting-started/miniconda/install/linux-install
- https://github.com/3-manifolds/Sage_macOS/releases/latest

## 验证命令

只有能导入 SageMath 并完成一段小型精确计算的运行时，才算可用：

```bash
<python-command> - <<'PY'
try:
    from sage.all import *
except Exception:
    from sageall import *
print(factor(2024))
R = PolynomialRing(QQ, names=("x",))
(x,) = R._first_ngens(1)
print((x**2 - 1).factor())
print(Matrix(ZZ, [[1, 2], [3, 4]]).det())
PY
```

## 已有 conda

优先使用命令级 conda-forge channel，不要改用户的全局 conda 配置：

```bash
conda create -n sage -c conda-forge --override-channels sage -y
conda run -n sage python -c "from sage.all import *; print(factor(2024))"
```

记录运行时路径时可用：

```bash
conda run -n sage python -c "import shutil, sys; print(sys.executable); print(shutil.which('sage') or '')"
conda run -n sage sage --version
```

## macOS 或 Linux 上没有 conda

如果 `command -v conda` 没有返回路径，不要直接安装。必须先询问用户是否允许安装 Miniconda，例如：

> 当前没有检测到 conda。是否允许我在你的用户目录安装 Miniconda，然后用 conda-forge 创建 SageMath 环境？

只有用户明确同意后，才能把 Miniconda 安装到用户家目录。SageMath 包仍然必须从 conda-forge 安装，并使用命令级 channel 参数，不修改用户全局 conda 配置。

```bash
os_name="$(uname -s)"
arch="$(uname -m)"
case "$os_name" in
  Darwin) miniconda_os="MacOSX" ;;
  Linux) miniconda_os="Linux" ;;
  *) echo "当前安装片段不支持这个系统：$os_name"; exit 1 ;;
esac
case "$arch" in
  arm64) miniconda_arch="arm64" ;;
  x86_64) miniconda_arch="x86_64" ;;
  aarch64) miniconda_arch="aarch64" ;;
  *) echo "当前安装片段不支持这个架构：$arch"; exit 1 ;;
esac
curl -fsSLo Miniconda3.sh "https://repo.anaconda.com/miniconda/Miniconda3-latest-${miniconda_os}-${miniconda_arch}.sh"
bash Miniconda3.sh -b -p "$HOME/miniconda3"
"$HOME/miniconda3/bin/conda" create -n sage -c conda-forge --override-channels sage -y
"$HOME/miniconda3/bin/conda" run -n sage python -c "from sage.all import *; print(factor(2024))"
```

## macOS App 二进制版本

只有在 macOS 且用户偏好二进制应用时，才使用这条路线。

1. 打开最新 release：<https://github.com/3-manifolds/Sage_macOS/releases/latest>
2. 下载与 `uname -m` 匹配的 `.dmg`：Apple Silicon 使用 `arm64`，Intel 使用 `x86_64`。
3. 挂载磁盘镜像，把 SageMath app 复制到 `/Applications`。
4. 安装 release 推荐的 `.pkg`；它会创建 `/usr/local/bin/sage`。
5. 运行验证：

```bash
/usr/local/bin/sage -python - <<'PY'
from sage.all import *
print(factor(2024))
PY
```

## 运行时记录

如果需要让 skill 记住 SageMath 路径，可以在 `SKILL.md` 中写入 `sagemath-runtime` JSON 块，并用上面的验证命令确认可用。
