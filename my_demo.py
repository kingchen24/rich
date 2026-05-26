"""
Rich 核心架构复现 Demo
======================
这个脚本展示了 Rich 库的核心架构理解，从底层到高层逐一实现。

Rich 的架构层次：
┌─────────────────────────────────────┐
│        高层 API (print, inspect)     │  ← __init__.py
├─────────────────────────────────────┤
│         Console (渲染引擎)            │  ← console.py (~2100行)
├─────────────────────────────────────┤
│  Table | Panel | Tree | Layout ...   │  ← 各渲染组件
├─────────────────────────────────────┤
│        Text + Span + Style           │  ← text.py, style.py
├─────────────────────────────────────┤
│           Segment (最小单元)          │  ← segment.py
├─────────────────────────────────────┤
│   Windows Console API / ANSI 转义   │  ← _win32_console.py
└─────────────────────────────────────┘

核心设计模式：Protocol (__rich_console__)
- 任何实现了 __rich_console__ 方法的对象都可被 Rich 渲染
- 这类似于 Python 的迭代器协议，但用于终端渲染
"""

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.style import Style
from rich import box
from datetime import datetime


# ============================================================
# 1. 核心概念：Segment —— Rich 的最小渲染单元
# ============================================================
print("=" * 60)
print("1. Segment —— 核心渲染单元")
print("=" * 60)
print("""
Segment 是 Rich 的最小渲染单元，包含三个部分：
  - text: 文本内容
  - style: 样式 (颜色、粗体、斜体等)
  - control: 控制码 (光标移动、清屏等)

所有内容最终都会被拆解为 Segment 列表，然后渲染到终端。
""")


# ============================================================
# 2. 核心概念：Style —— 样式系统
# ============================================================
console = Console()

console.print("\n[bold cyan]2. Style —— 样式系统[/bold cyan]")
console.print("""
Style 支持：
  - 前景色/背景色 (16色、256色、真彩色)
  - 文本属性: bold, dim, italic, underline, blink, reverse, strike
  - 颜色系统自动降级 (TrueColor → 256 → 16 → 黑白)
""")

# 演示不同样式
styled_text = Text()
styled_text.append("粗体 ", Style(bold=True, color="red"))
styled_text.append("斜体 ", Style(italic=True, color="green"))
styled_text.append("下划线 ", Style(underline=True, color="blue"))
styled_text.append("反转 ", Style(reverse=True))
styled_text.append("删除线 ", Style(strike=True))
styled_text.append("暗淡 ", Style(dim=True, color="yellow"))
console.print(Panel(styled_text, title="Style 演示"))


# ============================================================
# 3. 核心概念：Text + Span —— 富文本
# ============================================================
console.print("\n[bold cyan]3. Text + Span —— 富文本系统[/bold cyan]")

text = Text("Hello, Rich World!")
text.stylize("bold red", 0, 5)      # "Hello" 红色粗体
text.stylize("italic green", 7, 11)  # "Rich" 绿色斜体
text.stylize("underline blue", 12, 17)  # "World" 蓝色下划线

console.print(Panel(text, title="Text 与 Span 演示"))
console.print("""
Span 是 (start, end, style) 三元组，
多个 Span 可以重叠，渲染时自动合并。
""")


# ============================================================
# 4. 核心概念：Renderable 协议 (__rich_console__)
# ============================================================
console.print("\n[bold cyan]4. __rich_console__ 协议[/bold cyan]")
console.print("""
任何实现了 __rich_console__(self, console, options) 的类，
都可以被 Rich 直接渲染。这是 Rich 的"鸭子类型"设计。

生成器 yield Segment 或 str，由 Console 依次消费。
""")


# ============================================================
# 5. Table —— Rich 最亮眼的功能
# ============================================================
console.print("\n[bold cyan]5. Table —— 终端表格[/bold cyan]")

table = Table(
    title="[bold magenta]Rich 核心模块一览[/bold magenta]",
    box=box.ROUNDED,
    header_style="bold cyan",
    border_style="bright_blue",
)

table.add_column("模块", style="green", width=22)
table.add_column("文件", style="dim")
table.add_column("行数", justify="right", style="yellow")
table.add_column("职责", style="bright_white")

table.add_row("Console", "console.py", "~2100", "核心渲染引擎，管理整个渲染管线")
table.add_row("Text/Span", "text.py", "~1100", "富文本系统，样式标记")
table.add_row("Style", "style.py", "~350", "颜色和文本样式定义")
table.add_row("Segment", "segment.py", "~150", "最小渲染单元")
table.add_row("Table", "table.py", "~600", "表格渲染组件")
table.add_row("Panel", "panel.py", "~200", "面板/边框渲染")
table.add_row("Layout", "layout.py", "~400", "布局系统")
table.add_row("Live", "live.py", "~300", "动态刷新显示")
table.add_row("Win32Console", "_win32_console.py", "~500", "Windows 控制台 API 包装")
table.add_row("~公共API~", "__init__.py", "~180", "print(), inspect() 等便捷函数")

console.print(table)


# ============================================================
# 6. 跨平台设计 —— Windows 兼容层
# ============================================================
console.print("\n[bold cyan]6. 跨平台渲染架构[/bold cyan]")

platform_info = Table(box=box.SIMPLE, show_header=False)
platform_info.add_column("key", style="cyan")
platform_info.add_column("value")

platform_info.add_row("检测", "console.py:66 → WINDOWS = sys.platform == 'win32'")
platform_info.add_row("ANSI路径", "Windows Terminal → 直接输出 ANSI 转义码")
platform_info.add_row("Legacy路径", "旧版 cmd/powershell → Win32 Console API (WriteConsoleW)")
platform_info.add_row("编码判断", "ConsoleOptions.ascii_only → encoding 不以 'utf' 开头时启用")
platform_info.add_row("颜色降级", "ColorSystem: TRUECOLOR → EIGHT_BIT → STANDARD → WINDOWS")

console.print(Panel(platform_info, title="跨平台设计"))


# ============================================================
# 7. 渲染管线
# ============================================================
console.print("\n[bold cyan]7. 渲染管线 (Rendering Pipeline)[/bold cyan]")

pipeline = Table(box=box.SIMPLE_HEAVY, show_header=True)
pipeline.add_column("步骤", style="yellow", width=6)
pipeline.add_column("说明", style="white")

pipeline.add_row("1", "renderable → __rich_console__() → Segment 流")
pipeline.add_row("2", "Segment 列表 → _render_buffer() → 带控制码的 buffer")
pipeline.add_row("3", "buffer → _check_buffer() → 决定渲染路径")
pipeline.add_row("4a", "ANSI路径: buffer → 转义码文本 → file.write()")
pipeline.add_row("4b", "Win32路径: buffer → legacy_windows_render() → WriteConsoleW()")
pipeline.add_row("5", "输出到终端 / Jupyter / SVG / HTML")

console.print(pipeline)


# ============================================================
# 8. 实战：手写一个 __rich_console__ 组件
# ============================================================
console.print("\n[bold cyan]8. 手写渲染组件[/bold cyan]")

from rich.segment import Segment
from typing import Iterable

class ProgressBar:
    """一个自定义进度条，实现了 __rich_console__ 协议"""
    def __init__(self, percent: float, width: int = 40):
        self.percent = min(max(percent, 0), 100)
        self.width = width

    def __rich_console__(self, console, options):
        filled = int(self.width * self.percent / 100)
        bar = "█" * filled + "░" * (self.width - filled)
        yield Segment(f"[{bar}] {self.percent:.1f}%")

console.print("理解协议后，写自定义组件极其简单：\n")
for p in [0, 25, 50, 75, 100]:
    console.print(ProgressBar(p))


# ============================================================
# 9. Markdown 支持
# ============================================================
console.print("\n[bold cyan]9. 标记语法[/bold cyan]")

console.print("""
Rich 内置类似 BBCode 的标记语法：
  [bold red]红色粗体[/bold red]
  [italic green]绿色斜体[/italic green]
  [underline blue]蓝色下划线[/underline blue]
  [link=https://github.com/Textualize/rich]可点击链接[/link]
  :smile: :rocket: :fire:  (emoji 支持)
""")


# ============================================================
# 10. 总结
# ============================================================
summary = Table(title="[bold yellow]Rich 架构设计精华[/bold yellow]", box=box.DOUBLE)
summary.add_column("设计亮点", style="cyan")
summary.add_column("详解", style="white")

summary.add_row(
    "Protocol 模式",
    "__rich_console__ 协议让任意对象可渲染，类似迭代器协议"
)
summary.add_row(
    "Segment 抽象",
    "所有内容统一为 Segment 流，渲染后端可插拔 (ANSI/Win32/HTML/SVG)"
)
summary.add_row(
    "颜色自动降级",
    "根据终端能力自动选择最佳色彩方案，无需手动适配"
)
summary.add_row(
    "零依赖核心",
    "核心功能无需第三方库，pygments + markdown-it-py 仅用于语法高亮和 Markdown"
)
summary.add_row(
    "Windows 原生支持",
    "通过 Win32 Console API (WriteConsoleW) 突破 GBK 编码限制"
)
summary.add_row(
    "懒渲染",
    "生成器 yield Segment，内存友好，支持无限长输出"
)

console.print(summary)
console.print(f"\n[dim]Demo 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]")
console.print("[bold green]✓ Rich 架构理解完成！[/bold green]")
