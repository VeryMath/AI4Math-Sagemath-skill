# 使用 conda-forge 安装 SageMath 10.9（提示词模板）

请根据用户当前操作系统（Windows / macOS / Linux）指导用户创建一个包含 SageMath 的 conda 环境。若用户没有 conda，先帮助用户安装 Miniconda；不要推荐 Anaconda。请严格按下面步骤执行，并在每一步后等待用户反馈结果。

## 1. 先检查是否安装 conda

- Windows（PowerShell）：

```powershell
conda --version
```

- macOS / Linux（终端）：

```bash
conda --version
```

若提示 `command not found` 或无法识别 `conda`，先执行下一节，帮助用户安装 Miniconda。若能正常显示版本号，直接跳到“配置 conda-forge 源”。

## 2. 如果没有 conda，安装 Miniconda

先确认用户的系统和 CPU 架构，再选择对应安装器。使用 Miniconda 官方安装器：

```text
https://repo.anaconda.com/miniconda/
```

### Windows

使用官方 Windows x86_64 安装器：

```text
https://repo.anaconda.com/miniconda/Miniconda3-latest-Windows-x86_64.exe
```

请帮助用户下载并运行这个安装器。安装选项建议：

- 安装范围选择 `Just Me`。
- 安装路径使用默认用户目录，避免中文、空格和系统目录。
- 不要要求管理员权限。
- 安装完成后打开新的 PowerShell。

然后验证：

```powershell
conda --version
```

若 PowerShell 仍然无法识别 `conda`，打开 Miniconda Prompt 执行：

```powershell
conda init powershell
```

关闭并重新打开 PowerShell 后，再次运行：

```powershell
conda --version
```

### macOS

先判断架构：

```bash
uname -m
```

Apple Silicon（`arm64`）使用：

```bash
curl -L -o ~/miniconda.sh https://repo.anaconda.com/miniconda/Miniconda3-latest-MacOSX-arm64.sh
bash ~/miniconda.sh -b -p "$HOME/miniconda3"
"$HOME/miniconda3/bin/conda" init zsh
```

Intel Mac（`x86_64`）使用：

```bash
curl -L -o ~/miniconda.sh https://repo.anaconda.com/miniconda/Miniconda3-latest-MacOSX-x86_64.sh
bash ~/miniconda.sh -b -p "$HOME/miniconda3"
"$HOME/miniconda3/bin/conda" init zsh
```

关闭并重新打开终端，或执行：

```bash
source ~/.zshrc
```

然后验证：

```bash
conda --version
```

### Linux

先判断架构：

```bash
uname -m
```

Linux x86_64 使用：

```bash
curl -L -o ~/miniconda.sh https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash ~/miniconda.sh -b -p "$HOME/miniconda3"
"$HOME/miniconda3/bin/conda" init bash
```

Linux aarch64 / arm64 使用：

```bash
curl -L -o ~/miniconda.sh https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-aarch64.sh
bash ~/miniconda.sh -b -p "$HOME/miniconda3"
"$HOME/miniconda3/bin/conda" init bash
```

关闭并重新打开终端，或执行：

```bash
source ~/.bashrc
```

然后验证：

```bash
conda --version
```

若用户使用 zsh，把上面的 `conda init bash` 改成：

```bash
"$HOME/miniconda3/bin/conda" init zsh
```

并重新打开终端，或执行：

```bash
source ~/.zshrc
```

## 3. 配置 conda-forge 源（建议 strict 优先级）

```bash
conda config --add channels conda-forge
conda config --set channel_priority strict
conda config --set show_channel_urls true
```

## 4. 配置清华镜像（适配国内网络）

参考：<https://mirrors.tuna.tsinghua.edu.cn/help/anaconda/>

建议写入（或覆盖）用户目录下的 `.condarc`：

- Linux/macOS：`~/.condarc`
- Windows：`C:\Users\<用户名>\.condarc`

推荐配置：

```yaml
channels:
  - conda-forge
  - defaults
show_channel_urls: true
default_channels:
  - https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/main
  - https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/r
  - https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/msys2
custom_channels:
  conda-forge: https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud
```

刷新索引缓存：

```bash
conda clean -i
```

## 5. 创建 conda 环境并安装 SageMath 10.9

```bash
conda create -n sagemath-env python=3.12 -y
```

激活环境：

- Windows（PowerShell / CMD）：

```powershell
conda activate sagemath-env
```

- macOS / Linux：

```bash
conda activate sagemath-env
```

安装 SageMath（通过 conda-forge）：

```bash
conda install -c conda-forge sage=10.9 -y
```

## 6. 验证 SageMath 是否可用

```bash
sage --version
python -c "from sage.all import *; print(factor(2024))"
```

若第二条失败，可改用：

```bash
python -c "from sageall import *; print(factor(2024))"
```

## 7. 常见问题排查（按系统给出）

- Windows：
  - 若 `conda activate` 无效，先执行 `conda init powershell`（或 `conda init cmd.exe`），重开终端。
  - 路径中含空格或中文时，建议使用新的纯英文目录重装 Miniconda。
- macOS：
  - Apple Silicon（M1/M2/M3）使用上面的 Miniconda `MacOSX-arm64` 安装器。
  - 若 shell 未加载 conda，执行 `conda init zsh` 后重开终端。
- Linux：
  - 若在服务器中安装，确认 shell 初始化脚本已加载 conda（`~/.bashrc` 或 `~/.zshrc`）。
  - 若网络慢，优先确认 `.condarc` 已正确应用清华镜像。

## 8. 给用户的收尾提示

环境创建完成后，后续所有 SageMath 相关命令都先执行：

```bash
conda activate sagemath-env
```

然后再运行 `sage` 或 Python 脚本。
