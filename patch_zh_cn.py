import re
from pathlib import Path

ROOT = Path("OptiScaler_src")
REPORT = []

def log(msg: str):
    print(msg)
    REPORT.append(msg)

# 1. Enforce /utf-8 globally via ItemDefinitionGroup (covers ALL ClCompile items,
#    including self-closing <ClCompile Include="..." /> entries; fixes MSB4232)
vcxproj_files = list(ROOT.rglob("*.vcxproj"))
log(f"Found {len(vcxproj_files)} .vcxproj files")
UTF8_DEF_BLOCK = (
    "  <ItemDefinitionGroup>\n"
    "    <ClCompile>\n"
    "      <AdditionalOptions>/utf-8 %(AdditionalOptions)</AdditionalOptions>\n"
    "    </ClCompile>\n"
    "  </ItemDefinitionGroup>\n"
)
for vp in vcxproj_files:
    txt = vp.read_text(encoding="utf-8", errors="replace")
    # only match attribute-less <ClCompile> definition blocks (ItemDefinitionGroup)
    if re.search(r"<ClCompile>\s*<AdditionalOptions>[^<]*/utf-8", txt):
        log(f"Already has /utf-8: {vp}")
        continue
    if "</Project>" not in txt:
        log(f"WARN: No </Project> found in {vp}")
        continue
    new_txt = txt.replace("</Project>", UTF8_DEF_BLOCK + "</Project>", 1)
    vp.write_text(new_txt, encoding="utf-8")
    log(f"Injected global /utf-8 ItemDefinitionGroup into {vp}")

# 2. Simplified Chinese UI translation dictionary (UI display strings only)
TRANSLATIONS = {
    "OptiScaler": "OptiScaler 简体中文版",
    "Save INI": "保存配置 (INI)",
    "Save": "保存",
    "Reset": "重置",
    "Cancel": "取消",
    "Close": "关闭",
    "Apply": "应用",
    "Enabled": "已启用",
    "Disabled": "已禁用",
    "Enable": "启用",
    "Disable": "禁用",
    "Default": "默认",
    "Auto": "自动",
    "None": "无",
    "Off": "关闭",
    "On": "开启",
    "Restart required": "需要重启游戏生效",
    "Restart Required": "需要重启游戏生效",
    "(Restart Required)": "(需重启游戏)",
    "Active": "运行中",
    "Inactive": "未激活",

    "Upscalers": "超分辨率设置 (Upscalers)",
    "Upscaler": "超分辨率后端",
    "Frame Generation": "帧生成设置 (Frame Generation)",
    "OptiFG": "OptiFG 帧生成",
    "Output Scaling": "输出分辨率缩放",
    "Sharpening": "锐化设置",
    "Sharpness": "锐化强度",
    "Quality Overrides": "画质预设覆盖",
    "Quality": "质量",
    "Balanced": "平衡",
    "Performance": "性能",
    "Ultra Performance": "超级性能",
    "Ultra Quality": "超高质量",
    "Native AA": "原生抗锯齿 (Native AA)",
    "DLAA": "DLAA 原生抗锯齿",
    "Overlays & Shortcuts": "面板与快捷键",
    "Hotkeys": "快捷键设置",
    "Logging": "日志设置",
    "Spoofing": "显卡伪装 (Spoofing)",
    "Advanced": "高级选项",
    "Plugins": "插件管理",
    "Status": "当前状态",
    "Info": "运行信息",

    "FG Input": "帧生成输入源 (FG Input)",
    "FG Output": "帧生成输出后端 (FG Output)",
    "No Frame Generation": "关闭帧生成",
    "Frame Generation Type": "帧生成类型",
    "Interpolation Count": "插帧数量 (1=2x, 2=3x, 3=4x, 5=6x)",
    "Extra Interpolation": "额外插帧数",
    "HUD Fix": "HUD 重影修复 (HUDFix)",
    "HUDFix": "HUD 重影修复 (HUDFix)",
    "HUD Fix Limit": "HUD 修复帧缓存上限",
    "HUDless": "无 HUD 渲染捕获",
    "Always Track": "始终追踪资源",
    "Immediate": "立即模式",
    "Async": "异步模式",
    "Make Depth Copy": "复制深度缓冲",
    "Make MV Copy": "复制运动矢量",
    "Use FG": "启用帧生成",
    "Enable FG": "启用帧生成",
    "Disable FG": "禁用帧生成",
    "Low Latency": "低延迟技术",
    "Reflex": "NVIDIA Reflex 低延迟",
    "XeLL": "Intel XeLL 低延迟",
    "Anti-Lag 2": "AMD Anti-Lag 2 低延迟",

    "DX12 Upscaler": "DX12 超分后端",
    "DX11 Upscaler": "DX11 超分后端",
    "Vulkan Upscaler": "Vulkan 超分后端",
    "Mipmap Bias": "Mipmap 纹理偏移",
    "Override Mipmap Bias": "覆盖 Mipmap 偏移",
    "Anisotropy": "各向异性过滤",
    "Override Anisotropy": "覆盖各向异性过滤",
    "Render Preset": "渲染预设 (Preset)",
    "DLSS Preset": "DLSS 模型预设",
    "XeSS Network Model": "XeSS 网络模型",
    "Use RCAS": "启用 RCAS 锐化",
    "RCAS Sharpness": "RCAS 锐化强度",
    "CAS Sharpness": "CAS 锐化强度",
    "Motion Vector Scale": "运动矢量缩放",
    "Restore Compute": "恢复计算着色器",
    "Resource Tracking": "资源追踪",
    "Debug": "调试选项",
    "Show FPS": "显示帧率浮窗",
    "Overlay": "性能监控浮窗",
    "Menu Key": "呼出菜单快捷键",
    "FPS Overlay Key": "帧率浮窗快捷键",
    "FPS Overlay": "帧率监控浮窗",
    "Scale": "界面缩放",
    "Menu Scale": "菜单缩放比例",
    "Font Scale": "字体缩放比例",
}

zh_chars = sorted({ch for val in TRANSLATIONS.values() for ch in val if ord(ch) > 127})
zh_literal = "".join(zh_chars)
log(f"Dictionary entries: {len(TRANSLATIONS)}, unique non-ASCII chars: {len(zh_chars)}")

# 3. Generate embedded C++ header from OFL-1.1 NotoSansSC subset
menu_dir = ROOT / "OptiScaler" / "menu"
if not menu_dir.exists():
    candidates = list(ROOT.rglob("menu_common.cpp"))
    if candidates:
        menu_dir = candidates[0].parent
log(f"Menu directory: {menu_dir}")

font_file = Path("NotoSansSC_subset.ttf")
if not font_file.exists():
    raise FileNotFoundError("NotoSansSC_subset.ttf not found! Ensure workflow generated it.")

font_bytes = font_file.read_bytes()
header_path = menu_dir / "zh_font_data.h"
hex_lines = []
for i in range(0, len(font_bytes), 16):
    chunk = font_bytes[i:i+16]
    hex_lines.append("    " + ", ".join(f"0x{b:02X}" for b in chunk) + ",")

header_content = (
    "// Embedded Noto Sans SC subset (SIL Open Font License 1.1 - Free for commercial & non-commercial use)\n"
    "#pragma once\n"
    "static const unsigned char _zh_noto_sans_sc_ttf[] = {\n"
    + "\n".join(hex_lines)
    + "\n};\n"
)
header_path.write_text(header_content, encoding="utf-8")
log(f"Generated {header_path} ({len(font_bytes)} bytes, OFL-1.1 Noto Sans SC)")

# 4. Inject embedded OFL-1.1 font loader into ImGui initialization
font_patched = False
zh_font_snippet = f'''
// --- [ZH-CN Embedded OFL-1.1 Font Injection] ---
{{
    ImGuiIO& _zh_io = ImGui::GetIO();
    static ImWchar _zh_ranges[4096] = {{ 0 }};
    if (_zh_ranges[0] == 0) {{
        ImFontGlyphRangesBuilder _zh_builder;
        static const ImWchar _zh_static_ranges[] = {{
            0x0020, 0x00FF, // Basic Latin
            0x2000, 0x206F, // General Punctuation
            0x3000, 0x30FF, // CJK Symbols and Punctuation / Kana
            0x4E00, 0x9FFF, // CJK Unified Ideographs
            0xFF00, 0xFFEF, // Halfwidth and Fullwidth Forms
            0
        }};
        _zh_builder.AddRanges(_zh_static_ranges);
        _zh_builder.AddText(reinterpret_cast<const char*>(u8"{zh_literal}"));
        ImVector<ImWchar> _zh_vec;
        _zh_builder.BuildRanges(&_zh_vec);
        int _zh_n = (_zh_vec.Size < 4095) ? _zh_vec.Size : 4095;
        for (int _i = 0; _i < _zh_n; ++_i) _zh_ranges[_i] = _zh_vec[_i];
        _zh_ranges[_zh_n] = 0;
    }}
    ImFontConfig _zh_cfg;
    _zh_cfg.MergeMode = true;
    _zh_cfg.PixelSnapH = true;
    _zh_cfg.FontDataOwnedByAtlas = false;
    _zh_io.Fonts->AddFontFromMemoryTTF((void*)_zh_noto_sans_sc_ttf, (int)sizeof(_zh_noto_sans_sc_ttf), 16.0f, &_zh_cfg, _zh_ranges);
}}
// --- [/ZH-CN Embedded OFL-1.1 Font Injection] ---
'''

for cpp in sorted(menu_dir.glob("*.cpp")):
    txt = cpp.read_text(encoding="utf-8", errors="replace")
    if "[ZH-CN Embedded OFL-1.1 Font Injection]" in txt:
        font_patched = True
        log(f"Font already patched in {cpp.name}")
        break
    m = re.search(r"([^\n]*(?:AddFontDefault|AddFontFromMemoryCompressed\w*|AddFontFromFileTTF)\s*\([^;]*\)\s*;)", txt)
    if m:
        insert_pos = m.end()
        m_pch = re.search(r'^#include\s+"pch\.h"[^\n]*\n', txt, re.MULTILINE)
        inc_pos = m_pch.end() if m_pch else 0
        new_txt = txt[:inc_pos] + '#include "zh_font_data.h"\n' + txt[inc_pos:insert_pos] + "\n" + zh_font_snippet + txt[insert_pos:]
        cpp.write_text(new_txt, encoding="utf-8")
        font_patched = True
        log(f"Injected embedded OFL-1.1 NotoSansSC loader into {cpp.name} after: {m.group(1).strip()}")
        break

if not font_patched:
    for cpp in sorted((ROOT / "OptiScaler").rglob("*.cpp")):
        txt = cpp.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"([^\n]*(?:AddFontDefault|AddFontFromMemoryCompressed\w*)\s*\([^;]*\)\s*;)", txt)
        if m:
            insert_pos = m.end()
            inc_rel = '#include "menu/zh_font_data.h"\n' if "menu/" not in str(cpp) else '#include "zh_font_data.h"\n'
            m_pch = re.search(r'^#include\s+"pch\.h"[^\n]*\n', txt, re.MULTILINE)
            inc_pos = m_pch.end() if m_pch else 0
            new_txt = txt[:inc_pos] + inc_rel + txt[inc_pos:insert_pos] + "\n" + zh_font_snippet + txt[insert_pos:]
            cpp.write_text(new_txt, encoding="utf-8")
            font_patched = True
            log(f"Injected embedded OFL-1.1 NotoSansSC loader into {cpp} after: {m.group(1).strip()}")
            break

# 5. Translate ImGui UI string literals safely
imgui_call_re = re.compile(
    r'(ImGui::(?:Text|TextWrapped|TextColored|BulletText|Checkbox|Button|SmallButton|'
    r'CollapsingHeader|TreeNode|TreeNodeEx|BeginCombo|Selectable|SetTooltip|MenuItem|'
    r'SliderFloat|SliderInt|InputInt|InputFloat|RadioButton|Begin|BeginTabItem|Combo)\s*\([^;]*?\))',
    re.DOTALL
)

def translate_literal(match):
    full = match.group(0)
    def repl_str(sm):
        quote_content = sm.group(1)
        if "##" in quote_content:
            visible, id_part = quote_content.split("##", 1)
            suffix = "##" + id_part
        else:
            visible, suffix = quote_content, ""
        stripped = visible.strip()
        if stripped in TRANSLATIONS:
            leading = visible[:len(visible) - len(visible.lstrip())]
            trailing = visible[len(visible.rstrip()):]
            return f'"{leading}{TRANSLATIONS[stripped]}{trailing}{suffix}"'
        return sm.group(0)
    return re.sub(r'"([^"\\]*(?:\\.[^"\\]*)*)"', repl_str, full)

total_replaced = 0
for cpp in sorted(menu_dir.glob("*.cpp")):
    txt = cpp.read_text(encoding="utf-8", errors="replace")
    new_txt = imgui_call_re.sub(translate_literal, txt)
    if new_txt != txt:
        diffs = sum(1 for a, b in zip(txt.splitlines(), new_txt.splitlines()) if a != b)
        cpp.write_text(new_txt, encoding="utf-8")
        total_replaced += diffs
        log(f"Translated {diffs} UI lines in {cpp.name}")

log(f"Total UI lines translated: {total_replaced}, font_patched={font_patched}")
Path("patch_report.txt").write_text("\n".join(REPORT), encoding="utf-8")
