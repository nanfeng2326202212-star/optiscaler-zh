import re
import sys
from pathlib import Path

ROOT = Path("OptiScaler_src")
REPORT = []

SIGNATURE = "阿帧自用汉化免费分享，好用欢迎支持用爱发电"


def log(msg: str):
    print(msg)
    REPORT.append(msg)


# ----------------------------------------------------------------------------
# 1. Translation dictionary.  Keys are the raw literal text as it appears in the
#    C++ source (so "\n" here means backslash + n).  "##ID" suffixes are split
#    off before lookup and re-appended afterwards, INI keys and log strings are
#    never touched.
# ----------------------------------------------------------------------------
_DICT_BLOB = r'''
Upscalers ||| 超分辨率
Upscaling ||| 超分辨率
Upscaler ||| 超分后端
Upscaler Debug View ||| 超分调试视图
Upscaler Quality ||| 超分画质
Upscaler Ratio ||| 超分比例
Upscale Ratio Override ||| 超分比例覆盖
Frame Gen ||| 帧生成
Frame Generation ||| 帧生成
Frame Generation mode ||| 帧生成模式
Frame Generation Type ||| 帧生成类型
Interpolation Count ||| 插帧数量
Extra Interpolation ||| 额外插帧
Latency ||| 延迟
Low Latency ||| 低延迟
Textures ||| 纹理
Compatibility ||| 兼容性
Menu ||| 菜单
Quirks ||| 特殊情况
Status ||| 状态
Custom ||| 自定义
Custom Tab ||| 自定义标签页
Customise this tab ||| 自定义此标签页
Reset Custom Tab ||| 重置自定义标签页
Nothing picked yet, choose the boxes in Menu > Custom Tab ||| 还没有选择任何内容，请到「菜单 > 自定义标签页」里勾选卡片
None of the picked boxes are available right now ||| 已勾选的卡片当前都不可用

Sharpness ||| 锐化
Output Scaling ||| 输出缩放
Quality ||| 质量
Balanced ||| 平衡
Performance ||| 性能
Ultra Performance ||| 超级性能
Ultra Quality ||| 超高质量
Native AA ||| 原生抗锯齿
DLAA ||| DLAA 原生抗锯齿
All Ratios ||| 全部比例
Ratio ||| 比例
Enable ||| 启用
Enabled ||| 已启用
Disabled ||| 已禁用
Apply ||| 应用
Apply Change ||| 应用修改
Apply Changes ||| 应用修改
Apply Limit ||| 应用限制
Apply Target ||| 应用目标
Apply Timing Changes ||| 应用时序修改
Save ||| 保存
Save Settings ||| 保存设置 (INI)
Save Settings and restart the game to apply ||| 保存设置并重启游戏后生效
Save Settings and restart to apply the changes ||| 保存设置并重启后生效
Save Settings and restart the game: XeFG keeps the low latency output it started with ||| 保存设置并重启游戏：XeFG 会沿用启动时的低延迟输出
Save Settings and restart the game for Enable and Pattern changes to apply ||| 保存设置并重启游戏，启用状态与特征匹配才会生效
Close ||| 关闭
Reset ||| 重置
Reset List ||| 重置列表
Reset Target ||| 重置目标
Reset Limit ||| 重置限制
Reset FG Rect ||| 重置帧生成区域
Reset Camera Values ||| 重置相机参数
Reset Neural Values ||| 重置神经网络参数
Reset OptiSharpen Values ||| 重置 OptiSharpen 参数
Reset Depth Values ||| 重置深度参数
Reset Rows & Spacing ||| 重置行与间距
Reset Appearance ||| 重置外观
Reset Accent Color ||| 重置强调色
Reset BG Colour ||| 重置背景色
Reset Static Position (Follow Cursor) ||| 重置固定位置 (改为跟随鼠标)
Set ||| 设置
Set Static Position ||| 设置固定位置
Set as FPS Limit ||| 设为帧率上限
Default ||| 默认
Auto ||| 自动
None ||| 无
Off ||| 关
On ||| 开
OFF ||| 关
Yes ||| 是
No ||| 否
Idle ||| 空闲
Enabled here ||| 此处启用
Active ||| 运行中
Inactive ||| 未激活

Upscalers ||| 超分辨率
Init Flags ||| 初始化标志
Auto Exposure ||| 自动曝光
Depth Inverted ||| 深度反转
HDR ||| HDR
Jitter Cancellation ||| 抖动取消
Display Res. MV ||| 显示分辨率运动矢量
Dynamic Res. (DRS) ||| 动态分辨率 (DRS)
Disable Reactive Mask ||| 禁用响应遮罩
Use Reactive Mask as Transparency Mask ||| 将响应遮罩用作透明遮罩
React. Mask Bias ||| 响应遮罩偏移
Use Binary Reactive Mask ||| 使用二值响应遮罩
Option disabled because the game doesn't provide a Reactive mask ||| 该选项不可用：游戏没有提供响应遮罩
You shouldn't need to change it ||| 一般不需要改动
Might help with purple hue in some games ||| 可能修复部分游戏画面发紫的问题
Fix for games that send motion data with preapplied jitter ||| 修复那些运动矢量已预先抖动过的游戏
Mostly a fix for Unreal Engine games\nTop left part of the screen will be blurry ||| 主要用于修复虚幻引擎游戏\n屏幕左上角会出现模糊
Enable if the game uses dynamic resolution\nPrevents FSR 4 from switching models when the render size changes ||| 游戏使用动态分辨率时启用\n可防止 FSR 4 在渲染分辨率变化时切换模型
Some Unreal Engine games need this\n\nTry using if colours flickering or\nobjects have ghosting trails ||| 部分虚幻引擎游戏需要此项\n\n画面色彩闪烁或物体有拖影时\n可以试试开启
Allows the use of a Reactive mask\nKeep in mind that a Reactive mask sent to DLSS\nwill not produce a good image in combination with FSR/XeSS ||| 允许使用响应遮罩\n注意：把响应遮罩喂给 DLSS\n再配合 FSR/XeSS 时画质会变差
Values above 0 activate usage of Reactive mask ||| 大于 0 时启用响应遮罩
Will use more VRAM, but Uniscaler needs this\nMaybe some other games might need too ||| 会占用更多显存，Uniscaler 需要它\n个别其他游戏可能也需要
Will use more VRAM, but some games might need this ||| 会占用更多显存，部分游戏可能需要
Press any key... ||| 请按下按键...
Escape to cancel, Backspace to unbind ||| Esc 取消，Backspace 解除绑定
Key combinations are currently NOT supported! ||| 目前不支持组合键！
Keybinds ||| 快捷键
Menu Scale ||| 菜单缩放
FPS Overlay ||| 帧率浮窗
FPS Overlay Enabled ||| 启用帧率浮窗
Logging ||| 日志
Log Level ||| 日志级别
To File ||| 输出到文件
To Console ||| 输出到控制台
Single File ||| 单文件
Light Theme ||| 浅色主题
Theme and Color ||| 主题与颜色
Accent Colour ||| 强调色
Background Colour ||| 背景色
Blur Strength ||| 模糊强度
Appearance ||| 外观
Presets ||| 预设
Layout ||| 布局
Graph Height ||| 图表高度
Text ||| 文字
Font ||| 字体
Menu font ||| 菜单字体
Font Size ||| 字体大小
Letter Spacing ||| 字间距
Update Interval ||| 刷新间隔
Text Shadow ||| 文字阴影
Shadow Strength ||| 阴影强度
Colors ||| 颜色
Use Theme ||| 使用主题配色
Share Settings ||| 分享设置
Copy Code ||| 复制代码
Paste Code ||| 粘贴代码
Copies your overlay settings as a code to keep or share ||| 把浮窗设置导出成一段代码，方便保存或分享
Applies a copied code. Settings it doesn't list go back to their defaults. ||| 应用粘贴的代码，代码里没写到的项会恢复默认值
Choose a Windows system font or enter any custom .ttf/.otf file below ||| 选择 Windows 系统字体，或在下面填写自定义 .ttf/.otf 文件
A file in C:\\Windows\\Fonts or a full path, Enter applies it ||| 填 C:\\Windows\\Fonts 里的文件名或完整路径，回车生效
Before the overlay's scale, the far left is the menu's font size ||| 在浮窗缩放之前生效，最左边等于菜单的字体大小
Extra horizontal tracking in pixels between characters ||| 字符之间额外的水平间距 (像素)
Names like FPS: and Avg: ||| 例如 FPS: 和 Avg: 这类标签
The numbers ||| 数值本身
How often FPS and times change, averaged in between. Higher is easier to read. ||| 帧率与耗时的刷新频率，中间取平均。调高更易读。
Thickness and darkness of the shadow, thickness of the outline ||| 阴影的粗细与深浅，以及描边粗细
The menu theme's colors for the labels, values, graph and background ||| 使用菜单主题的配色：标签、数值、图表与背景
Horizontal ||| 水平
Overlay Position ||| 浮窗位置
Horizontal Position ||| 水平位置
Vertical Position ||| 垂直位置
Overlay Type ||| 浮窗样式
Presets of the rows, Custom shows the ones chosen in Rows.\nThe Overlay Cycle key switches between them. ||| 各行内容的预设，自定义则显示「行」里勾选的内容。\n切换浮窗快捷键可在预设间轮换。
Scale ||| 缩放
Size of the FPS overlay, independent from the menu scale unless set to Same as menu ||| 帧率浮窗的大小，与菜单缩放独立，除非设为「与菜单相同」
Rows ||| 行
FPS Row ||| 帧率行
Just the number, or with the API, frame time or average FPS, frame generation and upscaler ||| 只显示数字，也可以带上 API、帧耗时、平均帧率、帧生成与超分器信息
Row Spacing ||| 行间距
Custom's rows back to the ones of Full + Graph ||| 把自定义行恢复为「完整 + 图表」
Size ||| 大小
Zoom Factor ||| 缩放倍数
Border Size ||| 边框宽度
Positioning ||| 定位
Static Pos X ||| 固定 X 坐标
Static Pos Y ||| 固定 Y 坐标
(Currently following cursor) ||| (当前跟随鼠标)
Cursor Offset X ||| 鼠标偏移 X
Cursor Offset Y ||| 鼠标偏移 Y

Upscale Ratio Override ||| 超分比例覆盖
Override all ||| 覆盖全部
Overrides every upscaler preset with the set value\n\n1.5x on a 1080p screen means an internal res of 720p\n1080 / 1.5 = 720 ||| 用同一个值覆盖所有超分预设\n\n在 1080p 屏幕上 1.5x 表示内部渲染 720p\n1080 / 1.5 = 720
Override per quality preset ||| 按画质预设分别覆盖
Lets you override each preset's ratio individually\nNote that not every game supports every quality preset\n\n1.5x on a 1080p screen means internal resolution of 720p\n1080 / 1.5 = 720 ||| 可以单独设置每个预设的比例\n注意并非所有游戏都支持所有画质预设\n\n在 1080p 屏幕上 1.5x 表示内部渲染 720p\n1080 / 1.5 = 720
Enable Motion Adaptive Sharpness ||| 启用运动自适应锐化
Enables sharpness adjustments according to the motion ||| 根据运动情况自动调整锐化强度
Clamp Output ||| 限制输出范围
Clamps the final image to the [0, 1] range.\n\nPrevents overshoot artifacts such as bright halos or negative colors.\nRecommended for LDR pipelines; optional for HDR depending on tone-mapping.\n\nOff when not set, games that report SDR can still send HDR color ||| 把最终画面限制在 [0, 1] 范围内。\n\n可避免过冲产生的亮边（光环）或负值颜色。\nLDR 流程建议开启；HDR 取决于色调映射，可选。\n\n未设置时关闭，报告 SDR 的游戏也可能送出 HDR 颜色
Neural Model ||| 神经网络模型
Model A: Standard sharpening.\nModel B: Edge-enhanced. ||| 模型 A：标准锐化。\n模型 B：边缘增强。
Edge Response ||| 边缘响应
Controls how the sharpening adapts to the detected edges.\n\nNegative values smooth the edges.\nPositive values enhance the edges.\n0 is uniform. ||| 控制锐化如何随检测到的边缘变化。\n\n负值让边缘更平滑。\n正值强化边缘。\n0 表示均匀处理。
Normal: The final image.\nSharpening map: The sharpening that gets applied, plain gray means no change.\nResidual map: Where the network wants to change the image. ||| 正常：最终画面。\n锐化图：实际施加的锐化，纯灰表示没有变化。\n残差图：网络想要改动的位置。
Model ||| 模型
Natural D10 (default): Natural sharpening.\nCrisp D10 p50: Stronger.\n(fp16 packed): The same networks in half precision, written for packed math.\nFaster on Dx12 / Vulkan, Dx11 runs them in fp32.\nAll use a 25 tap (5x5) window and overshoot the local range by up to 15%.\nEach model scales the strength, the top of the slider is its best point. ||| Natural D10 (默认)：自然锐化。\nCrisp D10 p50：更锐利。\n(fp16 packed)：同样的网络改用半精度，针对打包运算优化。\n在 DX12 / Vulkan 上更快，DX11 仍以 fp32 运行。\n都使用 25 抽头 (5x5) 窗口，局部范围过冲最多 15%。\n每个模型都会按强度缩放，滑块顶端是它的最佳点。
Normal: The final image.\nSharpening map: The relative luma change, plain gray means no change.\nChange magnitude: How much each pixel changes, black means no change. ||| 正常：最终画面。\n锐化图：亮度的相对变化，纯灰表示没有变化。\n变化幅度：每个像素改动多少，纯黑表示没有变化。
DA + MAS Debug ||| DA + MAS 调试视图
Enable DA + MAS debug views\nBlue tint for DA detected edges\n\nMore red areas will have more sharpness applied\nGreen areas will get reduced sharpness ||| 启用 DA + MAS 调试视图\n蓝色表示 DA 检测到的边缘\n\n越红的区域锐化越强\n绿色区域锐化会减弱
MAS Debug ||| MAS 调试
Areas that are more red will have more sharpness applied\nGreen areas will get reduced sharpness ||| 越红的区域锐化越强\n绿色区域锐化会减弱
Contrast Enabled ||| 启用对比度控制
Controls sharpness at high contrast areas. ||| 控制高对比区域的锐化强度。
Contrast ||| 对比度
Lowers sharpness at high contrast areas. ||| 降低高对比区域的锐化强度。
MotionSharpness ||| 运动锐化
Maximum amount of sharpness that motion can add or remove.\n\nNegative values reduce sharpening in motion (recommended).\nPositive values increase sharpening in motion.\n\nThe final adjustment scales with motion and is capped at this value. ||| 运动可以增加或减少的最大锐化量。\n\n负值在运动中减弱锐化 (推荐)。\n正值在运动中增强锐化。\n\n最终调整量随运动强度缩放，并以该值为上限。
MotionThreshod ||| 运动阈值
Minimum motion required before motion-based sharpening adjustment begins.\n\nHigher values ignore small movements (more stable).\nLower values react to subtle motion (more sensitive). ||| 开始进行运动锐化调整所需的最小运动量。\n\n调高会忽略小幅运动 (更稳定)。\n调低会对细微运动做出反应 (更灵敏)。
MotionRange ||| 运动范围
Defines the motion range over which the effect ramps from zero to full strength.\n\nValues above the threshold are mapped into this range.\nLarger values make the response smoother and more gradual.\nSmaller values make the effect react more quickly and aggressively. ||| 定义效果从 0 到满强度过渡的运动区间。\n\n超过阈值的运动量会映射到该区间。\n数值越大过渡越平缓。\n数值越小反应越快越激进。
Override ||| 覆盖
Strength ||| 强度
Method ||| 算法
Ignores the value sent by the game\nand uses the value set below ||| 忽略游戏传入的数值\n改用下面设置的数值

Upscalers ||| 超分辨率
Depth Bias ||| 深度偏移
Depth Scale ||| 深度缩放
Ignores small depth differences before edge detection.\n\nHigher values reduce flickering and noise from minor depth changes, but may soften real geometry edges.\nLower values preserve fine detail but can cause unstable or noisy edge detection. ||| 边缘检测前忽略小幅深度差异。\n\n调高可减少细微深度变化带来的闪烁和噪点，但可能让真实几何边缘变软。\n调低可保留细节，但边缘检测可能不稳定或有噪点。
Controls how strongly sharpening is reduced across depth edges.\n\nHigher values more aggressively prevent sharpening across object boundaries (reduces halos).\nLower values allow more sharpening to pass across edges (sharper but riskier). ||| 控制跨越深度边缘时锐化衰减的强度。\n\n调高会更积极地阻止跨物体边界的锐化 (减少光环)。\n调低会让更多锐化穿过边缘 (更锐利但有风险)。
Background Alpha ||| 背景透明度
Corner Rounding ||| 圆角
Debug View ||| 调试视图
Enable Debug View ||| 启用调试视图
Interpolated frames only ||| 仅显示插值帧
Show Debug ||| 显示调试信息
Debug ||| 调试
Common ||| 常用
Uncommon ||| 不常用
Required for Debug flags to work correctly ||| 调试标志要正常工作需先勾选此项
Raw DispatchFlags: ||| 原始 DispatchFlags：
Watermark ||| 水印
Enable Watermark ||| 启用水印
Dump (Shift+Del) ||| 导出 (Shift+Del)
frames ||| 帧
Status: ||| 状态：
Extra shaders: ||| 额外着色器：
Open Wiki ||| 打开 Wiki
Compatibility list, known issues and FG options explained ||| 兼容性列表、已知问题与帧生成选项说明
Upscaler is not active ||| 超分器未激活
(Failed to hook) ||| (挂钩失败)
(Potential FSR3 fallback) ||| (可能是 FSR3 回退)
(DRS) ||| (DRS)
(Off) ||| (关)
No denoise ||| 不做降噪
Upscaler used when Ray Reconstruction is turned on in the game. ||| 游戏里开启光线重建时使用的超分器。
No DLSSD can run on this GPU, so the game doesn't offer Ray Reconstruction.\nPicking an upscaler here lets you turn it on in the game. ||| 这块显卡跑不了 DLSSD，所以游戏不提供光线重建。\n在这里选一个超分器后，就能在游戏里开启。
This upscaler can't denoise.\nWith DLSSD on in the game, image may look grainy or noisy. ||| 这个超分器不能降噪。\n游戏里开着 DLSSD 时画面可能有颗粒或噪点。
DLSSD is on in the game, but this upscaler can't denoise.\nImage may look grainy or noisy. ||| 游戏里开着 DLSSD，但这个超分器不能降噪。\n画面可能有颗粒或噪点。
This usually happens due to using tools\nsuch as Nvidia App or Nvidia Inspector ||| 这通常是因为用了 Nvidia App 或\nNvidia Inspector 之类的工具
Render Presets Override ||| 渲染预设覆盖
Current Preset: Default ||| 当前预设：默认
Current Preset: %c ||| 当前预设：%c
Presets are overridden externally ||| 预设已被外部工具覆盖
Selecting setting below will disable that external override\n ||| 选择下面的设置会取消那个外部覆盖\n
Each render preset has it strengths and weaknesses\nOverride to potentially improve image quality\nPress apply after enable/disable ||| 每个渲染预设各有优劣\n覆盖后可进一步改善画质\n启用/禁用后请按「应用」
Each render preset has it strengths and weaknesses\nOverride to potentially improve image quality\nPress Apply after enable/disable ||| 每个渲染预设各有优劣\n覆盖后可进一步改善画质\n启用/禁用后请按「应用」
Use Generic App Id with DLSS ||| DLSS 使用通用 App ID
Use generic appid with NGX\nFixes OptiScaler preset override not working with certain games\nRequires a game restart ||| NGX 使用通用 appid\n修复 OptiScaler 预设覆盖在部分游戏无效的问题\n需要重启游戏
If you are using an AMD/Intel GPU, then make sure you have fakenvapi ||| 如果你用 AMD/Intel 显卡，请确认已装 fakenvapi
Network Models ||| 网络模型
Don't Use NTShared ||| 不使用 NTShared
Use CopyResource for Inputs ||| 输入使用 CopyResource
Use CopyResource for Output ||| 输出使用 CopyResource
FFX Upscaler ||| FFX 超分器
List of upscalers reported by FFX SDK ||| FFX SDK 报告的超分器列表
Input Color Space ||| 输入色彩空间
Select the input color space that the game uses.\nNon-Linear / sRGB: Might improve FSR4 upscaling quality, might increase ghosting.\nPQ: Rarest, might increase ghosting and break lights. ||| 选择游戏实际使用的输入色彩空间。\n非线性 / sRGB：可能提升 FSR4 画质，也可能增加拖影。\nPQ：极少见，可能增加拖影并让灯光出错。
FSR4 Preset ||| FSR4 预设
Each internal FSR4 preset is tuned for a specific resolution.\nSelecting an FSR4 preset won't change the in-game\nupscaler preset!!!\n\nPreset 0 is meant for FSR Native AA\nPreset 1 is meant for Quality/Ultra Quality\nPreset 2 is meant for Balanced\nPreset 3 is meant for Performance\nPreset 4 is meant for DRS\nPreset 5 is meant for Ultra Performance ||| 每个 FSR4 内部预设针对特定分辨率调校。\n选择 FSR4 预设不会改变游戏里的\n超分画质预设！！！\n\n预设 0 对应 FSR 原生抗锯齿\n预设 1 对应 质量/超高质量\n预设 2 对应 平衡\n预设 3 对应 性能\n预设 4 对应 DRS\n预设 5 对应 超级性能
FSR4 Model ||| FSR4 模型
FSR 4 network to run.\nAuto lets FFX pick the best one the GPU supports. ||| 要运行的 FSR 4 网络。\n自动 会让 FFX 挑选显卡支持的最优模型。
Top left: Dilated Motion Vectors\nTop right: Predicted Blend Factor ||| 左上：膨胀运动矢量\n右上：预测混合系数
FSR 3.1 Presets: ||| FSR 3.1 预设：
Stability ||| 稳定性
Motion ||| 运动
Velocity Factor ||| 速度系数
Value of 0.0f can improve temporal stability of bright pixels\nLower values are more stable with ghosting\nHigher values are more pixelly, but less ghosting ||| 取 0.0f 可提升亮部像素的时域稳定性\n数值越低越稳定但拖影更多\n数值越高颗粒感更强，但拖影更少
Reactive Scale ||| 响应缩放
Meant for development purpose to test if\nwriting a larger value to reactive mask, reduces ghosting. ||| 开发测试用：验证给响应遮罩写更大的值\n是否能减少拖影。
Shading Scale ||| 着色缩放
Increasing this scales FSR3.1 computed shading\nchange value at read to have higher reactiveness. ||| 调高会缩放 FSR3.1 读取时计算的\n着色变化值，让响应更灵敏。
Acc. Added Per Frame ||| 每帧累积增量
Corresponds to amount of accumulation added per frame\nat pixel coordinate where disocclusion occured or when\nreactive mask value is > 0.0f. Decreasing this and \ndrawing the ghosting object (IE no mv) to reactive mask \nwith value close to 1.0f can decrease temporal ghosting.\nDecreasing this could result in more thin feature pixels flickering. ||| 对应每帧在发生遮挡解除的像素坐标处、\n或响应遮罩值 > 0.0f 时叠加的累积量。\n调低它，并把拖影物体（即无运动矢量）\n以接近 1.0f 的值画进响应遮罩，可减轻时域拖影。\n调得过低会让细小特征像素更容易闪烁。
Min. Disocclusion Acc. ||| 最小遮挡解除累积
Increasing this value may reduce white pixel temporal\nflickering around swaying thin objects that are disoccluding \none another often. Too high value may increase ghosting. ||| 调高可减少细长物体互相遮挡解除时\n周围白色像素的时域闪烁。\n数值过高会增加拖影。
FSR FG Provider ||| FSR 帧生成后端
FFX frame generation and swapchain used by FSR FG\nCustom ones are from custom\\<name>\\ffx_fg(_vk) or plugins ||| FSR 帧生成使用的 FFX 帧生成与交换链\n自定义项来自 custom\\<name>\\ffx_fg(_vk) 或插件
Which copium do you choose? ||| 这次该信哪一种呢？
The data source to be used for FG\nThe native FG which the game supports ||| 帧生成使用的数据来源\n也就是游戏原生支持的帧生成
What backend to use instead of the real DLSSG ||| 用什么后端替代真正的 DLSSG
The FG that you will actually be using ||| 你实际会使用的帧生成
Change FG ||| 切换帧生成
FFX FG ||| FFX 帧生成
FFX FG Version ||| FFX 帧生成版本
Allow Async ||| 允许异步
Allow Async##2 ||| 允许异步##2
Enable Async for better FG performance\nMight cause crashes, especially with HUD Fix! ||| 启用异步可提升帧生成性能\n但可能导致崩溃，尤其是同时开了 HUD 修复！
Disable HW Flip Metering ||| 禁用硬件翻转计量
Overrides the AMD hardware flip metering requested by FSR ||| 覆盖 FSR 请求的 AMD 硬件翻转计量
Flip metering mode applied in the driver\nFSR only requests it in exclusive or borderless fullscreen ||| 由驱动施加的翻转计量模式\nFSR 只会在独占或无边窗口全屏时请求
FG Only Generated ||| 帧生成仅显示生成帧
Only Generated##2 ||| 仅生成帧##2
Display only FSR 3.1 Generated frames ||| 仅显示 FSR 3.1 生成的帧
Display only XeFG generated frames ||| 仅显示 XeFG 生成的帧
FG Rectangle Settings ||| 帧生成区域设置
Rectangle Settings ||| 区域设置
Rect Left ||| 区域左
Rect Top ||| 区域上
Rect Width ||| 区域宽
Rect Height ||| 区域高
Rect Left##2 ||| 区域左##2
Rect Top##2 ||| 区域上##2
Rect Width##2 ||| 区域宽##2
Rect Height##2 ||| 区域高##2
Frame generation rectangle, adjust for letterboxed content ||| 帧生成区域，用于适配带黑边的画面
Frame generation rectangle, adjust for letterboxed content##2 ||| 帧生成区域，用于适配带黑边的画面##2
Resets Frame generation rectangle ||| 重置帧生成区域
Resets Frame generation rectangle##2 ||| 重置帧生成区域##2
Reset FG Rect##2 ||| 重置帧生成区域##2
Frame Pacing Tuning ||| 帧节奏微调
Enable Tuning ||| 启用微调
Safety Margins in ms ||| 安全余量 (毫秒)
Safety margins in millisecons\nFSR default value: 0.1ms\nOpti default value: 0.01ms ||| 安全余量（毫秒）\nFSR 默认值：0.1ms\nOpti 默认值：0.01ms
Variance Factor ||| 方差系数
Variance factor\nFSR default value: 0.1\nOpti default value: 0.3 ||| 方差系数\nFSR 默认值：0.1\nOpti 默认值：0.3
Enable Hybrid Spin ||| 启用混合自旋
Allows pacing spinlock to sleep, should reduce CPU usage\nMight cause slow ramp up of FPS ||| 允许节奏自旋锁休眠，可降低 CPU 占用\n但帧率爬升可能变慢
Hybrid Spin Time ||| 混合自旋时间
How long to spin if FPTHybridSpin is true. Measured in timer resolution units.\nNot recommended to go below 2. Will result in frequent overshoots ||| FPTHybridSpin 为真时的自旋时长，单位为系统计时精度。\n不建议低于 2，否则会频繁超出目标。
Enable WaitForSingleObjectOnFence ||| 启用栅栏 WaitForSingleObject
Allows WaitForSingleObject instead of spinning for fence value ||| 用 WaitForSingleObject 等待栅栏值，而不是自旋
Show Detected UI ||| 显示检测到的 UI
Needs HUDless texture to compare with final image.\nUI elements and ONLY UI elements should have a pink tint! ||| 需要无 HUD 纹理与最终画面比较。\nUI 元素（且只有 UI 元素）应该带粉色调！
Draw UI over ||| 覆盖绘制 UI
Draws UI resource over the final image\nIf no UI visible, enable this! ||| 把 UI 资源画在最终画面之上\n看不到 UI 时请开启！
UI Premult. alpha ||| UI 预乘 Alpha
If UI is too bright, disable this option ||| UI 太亮时请关闭此项
Disable UI texture ||| 禁用 UI 纹理
For when the game sends a UI texture, but you want to disable it\nGreyed out while the game doesn't send one ||| 游戏送来了 UI 纹理但你想停用时使用\n游戏没送 UI 纹理时该项为灰色
Disable HUDless ||| 禁用无 HUD
Depth as ValidNow ||| 深度按 ValidNow 处理
Velocity as ValidNow ||| 运动矢量按 ValidNow 处理
HUDless as ValidNow ||| 无 HUD 按 ValidNow 处理
Accept First HUDless ||| 接受首个无 HUD
If source tags more than one HUDless, only use the first one ||| 来源标记了多个无 HUD 时只取第一个
Skip Config for HUDless ||| 跳过 ffxConfig 的无 HUD
Do not use HUDless set at ffxConfig ||| 不使用 ffxConfig 里设置的无 HUD
Skip Dispatch for HUDless ||| 跳过 ffxDispatch 的无 HUD
Do not use HUDless set at ffxDispatch ||| 不使用 ffxDispatch 里设置的无 HUD
Fix broken visuals ||| 修复画面异常
Makes a copy of the depth buffer\nCan fix broken visuals in some games on AMD GPUs under Windows\nCan cause stutters, so best to use only when necessary ||| 复制一份深度缓冲\n可修复部分游戏在 Windows + AMD 显卡下的画面异常\n可能导致卡顿，建议只在必要时使用
Skip Reset ||| 跳过重置
Don't use reset signals from FG Inputs ||| 不使用帧生成输入传来的重置信号
Frame Ahead ||| 领先帧数
Number of frames the FG is allowed to be ahead of the game\nMight prevent FG on/off switching, but also might cause issues ||| 帧生成允许领先游戏的帧数\n可能阻止帧生成反复开关，但也可能引发问题
FT Input ||| 帧耗时来源
Select source for frametime\nMight help frame pacing and stutter issues ||| 选择帧耗时的来源\n有助于改善帧节奏与卡顿
Hud Cutoff ||| HUD 截断
HUDFix ||| HUD 重影修复
Enable HUD stability fix, might cause crashes! ||| 启用 HUD 稳定性修复，可能导致崩溃！
Limit ||| 限制
Delay HUDless capture, high values might cause crash! ||| 延迟无 HUD 捕获，数值过大会崩溃！
Extended ||| 扩展
Extended format checks for possible HUDless\nMight cause crashes and slowdowns! ||| 对可能的无 HUD 做扩展格式检查\n可能导致崩溃与掉速！
Flip (Unity) ||| 翻转 (Unity)
Flip Velocity & Depth resources of Unity games ||| 翻转 Unity 游戏的运动矢量与深度资源
Flip Use Offset ||| 翻转使用偏移
Use height difference as offset ||| 用高度差作为偏移
Cache parallax scale ||| 缓存视差缩放
Might help achieve better image quality ||| 可能带来更好的画质
Might help achieve better image quality\nAnd potentially less ghosting ||| 可能带来更好的画质\n并进一步减少拖影
Immediate Capture ||| 立即捕获
Enables capturing of resources before shader execution.\nIncrease HUDless capture chances, but might cause capturing of unnecessary resources. ||| 在着色器执行前捕获资源。\n提高捕获到无 HUD 的机会，但可能把无用资源也抓进来。
Scale Depth to fix DLSS RR ||| 缩放深度以修复 DLSS RR
Fix for DLSS-D wrong depth inputs ||| 修复 DLSS-D 深度输入错误
Flip HUDless ||| 翻转无 HUD
Flip the HUDless texture\nGames can also request it with the Opti.Hudless.Flip parameter ||| 翻转无 HUD 纹理\n游戏也可以用 Opti.Hudless.Flip 参数请求
Disable HUDFix Resource Tracking ||| 禁用 HUD 修复资源追踪
Disables HUDFix resource tracking and\nreduces CPU overhead.\nUseful for MLFG which deals well with the HUD.\n\nAfter changing, please Save Settings and restart. ||| 关闭 HUD 修复的资源追踪，\n降低 CPU 开销。\n对能较好处理 HUD 的 MLFG 很有用。\n\n修改后请保存设置并重启。
Resource Blocking ||| 资源屏蔽
Block rarely used resources from using as HUDless \nto prevent flickers and other issues\n\nHUDfix enable/disable will reset the block list! ||| 阻止很少使用的资源被当作无 HUD\n以防止闪烁等问题\n\n开启/关闭 HUD 修复会重置屏蔽列表！
Relaxed Resource Check ||| 宽松资源检查
Relax resolution checks for HUDless by 32 pixels \nHelps games which use black borders for some \nresolutions and screen ratios (e.g. Witcher 3) ||| 无 HUD 的分辨率检查放宽 32 像素\n对部分分辨率/宽高比下有黑边的游戏有用\n（例如《巫师 3》）
FG Create List ||| 帧生成创建列表
FG Use List ||| 帧生成使用列表
Tracking Settings ||| 追踪设置
Always Track Heaps ||| 始终追踪堆
Disable RTV Tracking ||| 禁用 RTV 追踪
Disable SRV Tracking ||| 禁用 SRV 追踪
Disable UAV Tracking ||| 禁用 UAV 追踪
Disable OM Tracking ||| 禁用 OM 追踪
Disable SCR Tracking ||| 禁用 SCR 追踪
Disable SGR Tracking ||| 禁用 SGR 追踪
Disable DI Tracking ||| 禁用 DI 追踪
Disable DII Tracking ||| 禁用 DII 追踪
Disable Dispatch Tracking ||| 禁用 Dispatch 追踪
Disable tracking of CreateRenderTargetView\nThis might help filtering of wrong HUDless resources ||| 不追踪 CreateRenderTargetView\n有助于过滤错误的无 HUD 资源
Disable tracking of CreateShaderResourceView\nThis might help filtering of wrong HUDless resources ||| 不追踪 CreateShaderResourceView\n有助于过滤错误的无 HUD 资源
Disable tracking of CreateUnorderedAccessView\nThis might help filtering of wrong HUDless resources ||| 不追踪 CreateUnorderedAccessView\n有助于过滤错误的无 HUD 资源
Disable tracking of OMSetRenderTargets\nThis might help filtering of wrong HUDless resources ||| 不追踪 OMSetRenderTargets\n有助于过滤错误的无 HUD 资源
Disable tracking of SetComputeRootDescriptorTable\nThis might help filtering of wrong HUDless resources ||| 不追踪 SetComputeRootDescriptorTable\n有助于过滤错误的无 HUD 资源
Disable tracking of SetGraphicsRootDescriptorTable\nThis might help filtering of wrong HUDless resources ||| 不追踪 SetGraphicsRootDescriptorTable\n有助于过滤错误的无 HUD 资源
Disable tracking of DrawInstanced\nThis might help filtering of wrong HUDless resources ||| 不追踪 DrawInstanced\n有助于过滤错误的无 HUD 资源
Disable tracking of DrawIndexedInstanced\nThis might help filtering of wrong HUDless resources ||| 不追踪 DrawIndexedInstanced\n有助于过滤错误的无 HUD 资源
Disable tracking of Dispatch\nThis might help filtering of wrong HUDless resources ||| 不追踪 Dispatch\n有助于过滤错误的无 HUD 资源
Resource Settings ||| 资源设置
FG Make MV Copies ||| 帧生成复制运动矢量
Make a copy of motion vectors to use with OptiFG\nFor preventing corruptions that might happen ||| 给 OptiFG 复制一份运动矢量\n防止可能出现的画面损坏
FG Make Depth Copies ||| 帧生成复制深度
Make a copy of depth to use with OptiFG\nFor preventing corruptions that might happen ||| 给 OptiFG 复制一份深度\n防止可能出现的画面损坏
FG Scale Depth Max ||| 帧生成深度缩放上限
Depth values will be divided to this value ||| 深度值会除以该数值
Syncing Settings ||| 同步设置
FG Use Mutex for Present ||| 帧生成呈现使用互斥锁
Use mutex to prevent desync of FG and crashes\nDisabling might improve the perf but decrease stability ||| 用互斥锁防止帧生成失步与崩溃\n关闭可能提升性能但会牺牲稳定性
Accept HUDless candidates of any format ||| 接受任意格式的无 HUD 候选
UI Texture ||| UI 纹理
Use the UI texture the game blends on the frame in its last compute pass ||| 使用游戏在最后一个计算通道里混合到帧上的 UI 纹理
Unblend UI ||| 分离 UI
Rebuild the HUDless by removing the UI texture from the frame\nFSR-FG gets the UI only this way, DLSSG takes the UI texture directly ||| 去掉帧上的 UI 纹理来重建无 HUD\nFSR-FG 只能这样拿到 UI，DLSSG 则直接取 UI 纹理
Enable FSR3.1-FG Debug view\n\nTop left: Game Motion Vectors\nTop middle: GMV Depth\nTop right: Optical Flow MV\nMiddle: Interpolated frame only\nBottom left: Disocclusion mask\nBottom middle: Interpolation source (w/o UI)\nBottom right: HUDless resource ||| 启用 FSR3.1-FG 调试视图\n\n左上：游戏运动矢量\n上中：GMV 深度\n右上：光流运动矢量\n中间：仅插值帧\n左下：遮挡解除遮罩\n下中：插值来源（无 UI）\n右下：无 HUD 资源
Debug View##2 ||| 调试视图##2
Debug View##3 ||| 调试视图##3
Enable XeFG Debug view ||| 启用 XeFG 调试视图
Dynamic MFG ||| 动态 MFG
Dynamic MFG##xefg ||| 动态 MFG##xefg
Dynamic MFG##dlssg ||| 动态 MFG##dlssg
Force Dynamic MFG ||| 强制动态 MFG
DMFG FPS Target ||| 动态 MFG 目标帧率
Target FPS ||| 目标帧率
Target FPS##xefg ||| 目标帧率##xefg
Target FPS##dlssg ||| 目标帧率##dlssg
Use as FPS limit ||| 同时作为帧率上限
Use as FPS limit##xefg ||| 同时作为帧率上限##xefg
Use as FPS limit##dlssg ||| 同时作为帧率上限##dlssg
An active limit of 0 means auto-detect the display refresh rate ||| 上限设为 0 表示自动检测显示器刷新率
Changes the multiplier on the fly to hit the target FPS,\nup to the Frame Gen setting (at 2X: FG on or off). ||| 实时调整倍率以命中目标帧率，\n最高到帧生成设置的上限（2X 时即帧生成开或关）。
Changes the multiplier on the fly to hit the target FPS,\nfrom 2X up to the Frame Gen setting. ||| 实时调整倍率以命中目标帧率，\n从 2X 到帧生成设置的上限。
Presented FPS to aim for, never above the FPS limit.\nAuto: the FPS limit, or just under the refresh rate. ||| 想要达到的呈现帧率，不会超过帧率上限。\n自动：等于帧率上限，或略低于刷新率。
Also limits FPS to the target and uses the lowest\nmultiplier that reaches it. ||| 同时把帧率限制到目标值，并使用能达到目标的\n最低倍率。
Where FPS may land, as multipliers only come in steps:\nat most, around or at least the target FPS. ||| 帧率可能落在什么位置，因为倍率只能是整数档：\n至多、接近、或至少达到目标帧率。
Allow 1X ||| 允许 1X
Allow 1X##xefg ||| 允许 1X##xefg
Turns frame generation off when the game\nalone gets close enough to the target. ||| 当游戏自身的帧率已经接近目标时\n关闭帧生成。
Force Borderless ||| 强制无边窗口
Forces Borderless display mode\n\nFor best results, set fullscreen \nresolution to your display resolution\nMight cause some instability issues.\n\nNEEDS GAME RESTART TO BE ACTIVE! ||| 强制使用无边窗口显示模式\n\n为获得最佳效果，请把全屏分辨率\n设为显示器分辨率\n可能带来一些不稳定问题。\n\n需要重启游戏才生效！
UI Composition ||| UI 合成
Disable HUD/UI interpolation\nReverts back to previous XeFG 2 behaviour\n\nFixes artifacting transparent HUD/UI ||| 关闭 HUD/UI 插值\n回到旧版 XeFG 2 的行为\n\n可修复半透明 HUD/UI 的伪影
Ignore Init Checks ||| 忽略初始化检查
Ignores all prechecks for XeFG\nDon't use this option to skip MV size warning for UE games!\nIt might cause crashes and bad IQ! ||| 跳过 XeFG 的所有前置检查\n不要用这项来绕过 UE 游戏的运动矢量尺寸警告！\n可能导致崩溃和画质变差！
Restart the game to apply correct XeFG settings! ||| 重启游戏后才能应用正确的 XeFG 设置！
Requires disabling dilated motion vectors ||| 需要关闭膨胀运动矢量
Borderless display mode required! ||| 需要无边窗口显示模式！
XeFG only supports HDR10 ||| XeFG 只支持 HDR10
DLSSG only supports HDR10 ||| DLSSG 只支持 HDR10
Use Game's Reflex Markers ||| 使用游戏的 Reflex 标记
Driver pacing: %s ||| 驱动节奏：%s
Driver pacing: off, only the game's frames are shown ||| 驱动节奏：关闭，只显示游戏自身的帧
Needs exclusive fullscreen or a window covering the whole display ||| 需要独占全屏或覆盖整个显示器的窗口
The driver rejected the config: %08X, status %u ||| 驱动拒绝了该配置：%08X，状态 %u
The driver allows up to %dX, the FG replacement %dX ||| 驱动最多允许 %dX，帧生成替代为 %dX
AMD's driver only paces 2X by default. More needs a registry setting.\nButton below creates a .reg file next to the game's exe.\nRun it and restart your computer. ||| AMD 驱动默认只对 2X 做节奏控制，更高倍率需要改注册表。\n下面的按钮会在游戏 exe 旁边生成一个 .reg 文件。\n运行它并重启电脑。
AMD driver flip metering holds the flips of the generated frames\nAdaptive mode is FSR's and paces one generated frame,\nframe index mode paces more ||| AMD 驱动翻转计量会锁定生成帧的翻转\n自适应模式是 FSR 的，只对一帧生成帧做节奏\n帧索引模式可以控制更多帧
Create .reg file ||| 创建 .reg 文件
Create .reg file##flipmeter ||| 创建 .reg 文件##flipmeter
Saved %s ||| 已保存 %s
Double-click it and allow the change (needs admin), then restart Windows. The file says how to undo it. ||| 双击它并允许修改（需要管理员权限），然后重启 Windows。文件里写了如何撤销。
Double-click it and allow the change (needs admin), then restart Windows. ||| 双击它并允许修改（需要管理员权限），然后重启 Windows。
Couldn't create it: %s ||| 无法创建：%s
Updated camera rotation by: %.1fms ||| 相机旋转已更新：%.1fms
Not updating camera rotation ||| 未更新相机旋转
Paused, 3rd person detected ||| 已暂停（检测到第三人称）
Show static elements ||| 显示静态元素
For fine tuning the depth cutoff\nShows UI and depth cutoff areas\nAdjust depth cutoff so that only stuff like your gun and hands are marked ||| 用于微调深度截断\n会显示 UI 与深度截断区域\n调整深度截断，让只有枪和手这类东西被标记
Soft edge and strech fill the screen edges with the edge pixels,\nsoft edge blurs them more the further out it goes\nDither and noise use the unprojected image as fill\nand then some blending on the edges to fool the eye ||| 柔边与拉伸用边缘像素填补屏幕边缘，\n柔边越往外模糊越强\n抖动与噪点用反投影后的画面作为填充，\n再在边缘做混合来骗过眼睛
Depth cutoff ||| 深度截断
Selects how many elements close to the camera\nshould be shown over the reprojected image.\nThis prevents your gun from being moved in weird ways.\n\nUse \"Show static elements\" to help you adjust it\nUnreal Engine games are usually around 0.10\nCyberpunk is around 0.02 ||| 选择离相机多近的元素\n会叠加显示在重投影画面上。\n这能避免你的枪被奇怪地带着动。\n\n可以用「显示静态元素」来辅助调整\n虚幻引擎游戏通常在 0.10 左右\n《赛博朋克》约 0.02
Expands the cutoff area by this many depth pixels\nUse only when you see an outline left by the cutoff process ||| 按深度像素扩大截断区域\n只在看到截断过程留下轮廓时才需要
Late latch mouse ||| 延迟锁存鼠标
Reads the mouse right when the GPU starts the reprojection\ninstead of when the frame is presented on the CPU.\nLowers latency, especially when GPU bound ||| 在 GPU 开始重投影时读取鼠标，\n而不是等 CPU 提交帧时再读。\n可降低延迟，尤其是 GPU 瓶颈时
Direction cache ||| 方向缓存
Remembers what was around the camera in previous frames\nand uses it to fill the screen edges and the area under your hands.\nEdge fill mode is only used where the cache has nothing.\nShown with a blue tint in debug mode ||| 记住前几帧相机周围的内容，\n用来填补屏幕边缘和手部下方的区域。\n只有缓存里没有的地方才用边缘填充。\n调试模式下以蓝色调显示
Auto##parallax ||| 自动##parallax
Estimates the parallax scale from the game's motion vectors\nNeeds some walking around, until then the cache only follows rotation ||| 根据游戏的运动矢量估算视差缩放\n需要先走动一会儿，此前缓存只跟随旋转
Converts depth distances into the units of the camera position\nso the cache can follow the camera when you walk.\n0 = only follow rotation\nWrong values make the cache fill wobble while walking\nAlso used by the 3rd person detection\nUnreal Engine is usually around 1000 ||| 把深度距离换算成相机位置的单位，\n这样走动时缓存才能跟随相机。\n0 = 只跟随旋转\n数值不对会让缓存填充在走动时晃动\n第三人称检测也会用到它\n虚幻引擎通常在 1000 左右
Pause in 3rd person ||| 第三人称时暂停
Reprojection would swing the character around with the camera,\nso it gets paused while something in the middle of the screen follows the camera.\nUses the game's motion vectors and the cache parallax scale.\nVehicle cockpits can count as 3rd person too.\nDisable to keep reprojection always active ||| 重投影会让角色跟着相机甩动，\n所以当屏幕中央有物体跟随相机时会自动暂停。\n依据游戏的运动矢量和缓存视差缩放判断。\n载具座舱也可能被判定为第三人称。\n关闭此项可让重投影始终生效
(no usable motion vectors) ||| (没有可用的运动矢量)
(needs the parallax scale) ||| (需要设置视差缩放)
Res ||| 分辨率

Camera Near ||| 相机近平面
Camera Far ||| 相机远平面
Near: %.1f Far: %.1f ||| 近：%.1f 远：%.1f
Use FSR Input Values ||| 使用 FSR 输入值
Use Vert. Fov ||| 使用垂直视场角
Use Horz. Fov ||| 使用水平视场角
Vert. FOV ||| 垂直视场角
Horz. FOV ||| 水平视场角
Current method: %s ||| 当前方式：%s
FSR Anti-Lag 2.0 is the new name for AntiLag 2\nDon't ask me why ||| FSR Anti-Lag 2.0 就是 AntiLag 2 的新名字\n别问为什么
FPS Limit ||| 帧率上限
Reset Limit ||| 重置上限
Refresh Rate ||| 刷新率
Calculated Cap: %.1f ||| 计算得出的上限：%.1f
Active input: %s ||| 当前输入：%s
Active output: %s ||| 当前输出：%s
Incompatible: %s ||| 不兼容：%s
Set by XeFG: the game's own keeps its XeLL ||| 由 XeFG 设置：游戏自身的仍保留其 XeLL
Set by XeFG: the game's own keeps its XeLL (only the FPS limit is OptiScaler's) ||| 由 XeFG 设置：游戏自身的仍保留其 XeLL（只有帧率上限归 OptiScaler 管）
Using Reflex's limit with FSR FG has performance overhead ||| FSR 帧生成下使用 Reflex 限制会有性能开销

Output Scaling ||| 输出缩放
Upscales the image internally to a higher output resolution\nthen downscales it back to your display resolution\n\nValues <1.0 make the upscaler cheaper\nValues >1.0 make image sharper at the cost of performance\n\nIf greyed out, please check Git Wiki - Unreal Engine tweaks\n\nTarget res and total ratio at the bottom (max. total 3.0!) ||| 先在内部把画面超分到更高分辨率\n再降采样回你的显示器分辨率\n\n小于 1.0 可减轻超分负担\n大于 1.0 画面更锐利但更吃性能\n\n若为灰色，请查看 Git Wiki 的虚幻引擎调校\n\n目标分辨率与总比例见底部（总比例最大 3.0！）
Output Scaling is %s, Target Res: %dx%d (%.2f)\nJitter Count: %d ||| 输出缩放为 %s，目标分辨率：%dx%d (%.2f)\n抖动计数：%d
Magnifier ||| 放大镜
Enable Magnifier ||| 启用放大镜
Per shader GPU times ||| 各着色器 GPU 耗时
Upscaler GPU time: %.2fms (avg: %.2fms) ||| 超分 GPU 耗时：%.2fms（平均 %.2fms）
Frametime: %.2fms / %.1ffps (avg: %.1ffps) ||| 帧耗时：%.2fms / %.1ffps（平均 %.1ffps）
Range: %.2f ms - %.2f ms ||| 范围：%.2f ms - %.2f ms

Vsync ||| 垂直同步
V-Sync ||| 垂直同步
V-Sync Settings ||| 垂直同步设置
Override Vsync ||| 覆盖垂直同步
V-Sync On ||| 垂直同步开
V-Sync Off ||| 垂直同步关
Sync Int. ||| 同步间隔
Force V-Sync On/Off & Sync Interval options ||| 强制开关垂直同步与同步间隔选项
Force override the game's V-Sync settings.\n\nUseful for example when XeFG is locked to V-sync\nframe cap despite toggling Vsync off (e.g. Nioh 3)\n\nAfter changing, please Save Settings and restart. ||| 强制覆盖游戏的垂直同步设置。\n\n例如关掉垂直同步后 XeFG 仍被锁到\n垂直同步帧率上限时很有用（如《仁王 3》）\n\n修改后请保存设置并重启。
Controls the DXGI Present sync interval, which determines how\nthe swap chain waits for vertical refresh.\n\n0  = Present immediately, no VSync wait.\n1  = Sync to every refresh, normal VSync.\n2+ = Present every N refreshes, reducing effective frame rate.\n\nHigher values can reduce tearing but may increase latency and cap FPS.\nFor most games, use 0 for lowest latency or 1 for normal VSync. ||| 控制 DXGI Present 同步间隔，决定交换链\n如何等待垂直刷新。\n\n0  = 立即 Present，不等待垂直同步。\n1  = 每次刷新都同步，标准垂直同步。\n2+ = 每 N 次刷新 Present 一次，降低实际帧率。\n\n数值越大越不容易撕裂，但可能增加延迟并压低帧率。\n多数游戏建议 0（最低延迟）或 1（标准垂直同步）。
Present Mode ||| 呈现模式
Game's ||| 游戏设置
Game's present mode: %s ||| 游戏的呈现模式：%s
Overrides the game's Vulkan present mode, the game recreates its swapchain to apply it.\n\nImmediate: no V-Sync, tears.\nMailbox: no tearing, newest frame replaces the queued one.\nFIFO: V-Sync.\nFIFO Relaxed: V-Sync, tears when below the refresh rate.\nFIFO Latest Ready: V-Sync, shows the newest ready frame at each refresh.\n\nMailbox and FIFO Latest Ready can drop generated frames above the refresh rate.\nOnly modes the display supports are listed. ||| 覆盖游戏的 Vulkan 呈现模式，游戏会重建交换链来应用。\n\nImmediate：无垂直同步，会撕裂。\nMailbox：不撕裂，最新帧替换队列中的帧。\nFIFO：垂直同步。\nFIFO Relaxed：垂直同步，帧率低于刷新率时会撕裂。\nFIFO Latest Ready：垂直同步，每次刷新显示最新的就绪帧。\n\nMailbox 与 FIFO Latest Ready 在超过刷新率时会丢弃生成的帧。\n只列出显示器支持的模式。

Mipmap Bias ||| Mipmap 偏移
Mipmap Bias##2 ||| Mipmap 偏移##2
Can help with blurry textures in broken games\nNegative values will make textures sharper\nPositive values will make textures more blurry\n\nHas a small performance impact ||| 可改善部分游戏纹理模糊的问题\n负值让纹理更锐利\n正值让纹理更模糊\n\n对性能有轻微影响
MB Fixed Override ||| 固定值覆盖
MB Scale Override ||| 比例覆盖
Apply same override value to all textures ||| 对所有纹理应用同一个覆盖值
Apply override value as scale multiplier\nWhen using scale mode, please use positive\noverride values to increase sharpness! ||| 把覆盖值当作缩放倍数\n使用比例模式时，请用正的覆盖值\n来提升锐度！
MB Override All Textures ||| 覆盖所有纹理
Override all textures mipmap values\nNormally OptiScaler only overrides\nbelow zero mipmap values! ||| 覆盖所有纹理的 Mipmap 值\n通常 OptiScaler 只覆盖小于 0 的\nMipmap 值！
Calculate Mipmap Bias ||| 计算 Mipmap 偏移
Current : %.3f / %.3f, Target: %.3f ||| 当前：%.3f / %.3f，目标：%.3f
Current : %.3f / %.3f, Target: Base * %.3f ||| 当前：%.3f / %.3f，目标：基准 * %.3f
Current : %.3f / %.3f, Target: Base + %.3f ||| 当前：%.3f / %.3f，目标：基准 + %.3f
Current : %.3f / %.3f ||| 当前：%.3f / %.3f
Will be applied after RESOLUTION/PRESET change !!! ||| 将在分辨率/预设变化后应用 ！！！
Will might be applied after RESOLUTION/PRESET change !!! ||| 可能会在分辨率/预设变化后应用 ！！！
Force Anisotropic Filtering ||| 强制各向异性过滤
Anisotropic Filtering ||| 各向异性过滤
Modify Compare ||| 修改比较
Update comparison filters ||| 更新比较采样过滤器
Modify Min/Max ||| 修改最大/最小
Update min/max filters ||| 更新最大/最小采样过滤器
Skip Point Filters ||| 跳过点采样
Skip updating of point filters ||| 跳过点采样过滤器的更新

Upscaler Inputs ||| 超分输入
Hook the inputs of this API, needed before they can be used ||| 挂钩该 API 的输入，使用前必须先挂钩
Take the upscaler inputs from this API ||| 从这个 API 获取超分输入
Find the inputs by pattern matching ||| 按特征匹配寻找输入
Open Wiki ||| 打开 Wiki
Quirks / ASI ||| 特殊情况 / ASI
ASI ||| ASI
Active Quirks ||| 生效的特殊处理
Loaded ASI Plugins ||| 已加载 ASI 插件
Barriers overridden ||| 屏障已被覆盖
Resource Barriers ||| 资源屏障
Shaders ||| 着色器
Startup ||| 启动
Spoofing ||| 显卡伪装
Init Flags (active) ||| 初始化标志（生效中）
Detected ||| 检测结果
System ||| 系统
Hooks ||| 挂钩
HUDless Resources ||| 无 HUD 资源
Splash ||| 启动提示
Performance Overlay ||| 性能浮窗
nvngx.ini detected, please move over to using OptiScaler.ini and delete the old config ||| 检测到 nvngx.ini，请改用 OptiScaler.ini 并删除旧配置
Please select %s as upscaler from game options and load a save game to enable Opti settings.\nUpscalers don't always work in menus. ||| 请在游戏选项里选择 %s 作为超分器，并读取存档，才能启用 Opti 设置。\n超分在菜单里不一定生效。
Can't find nvngx.dll and libxess.dll and FSR inputs\nUpscaling support will NOT work. ||| 找不到 nvngx.dll、libxess.dll 和 FSR 输入\n超分功能将无法工作。
%s active, but currently not used by the game\nPlease load into the game ||| %s 已启用，但游戏当前没有使用\n请进入游戏
Please select %s Frame Generation in the game options\nYou might need to select %s first ||| 请在游戏选项里选择 %s 帧生成\n你可能需要先选择 %s
Upscaler is not active ||| 超分器未激活
amd_fidelityfx_dx12.dll is missing! ||| 缺少 amd_fidelityfx_dx12.dll！
libxess_fg.dll is missing! ||| 缺少 libxess_fg.dll！
Please put dlssg_to_fsr3_amd_is_better.dll into OptiScaler folder ||| 请把 dlssg_to_fsr3_amd_is_better.dll 放进 OptiScaler 文件夹
Please put dlss-enabler-headless.dll into OptiScaler folder ||| 请把 dlss-enabler-headless.dll 放进 OptiScaler 文件夹
Using a subset of features from DLSS Enabler ||| 正在使用 DLSS Enabler 的部分功能
Status ||| 状态
Clear ||| 清除
Clear##4 ||| 清除##4
Close##4 ||| 关闭##4
Upscaler Quality ||| 超分画质
Use Value ||| 使用数值
Loading ||| 加载中
Applied, Save Settings to keep it ||| 已应用，保存设置后才会保留
Likely doesn't do much ||| 大概没什么用
Frame Generation mode\nDefault follows the game's DLSS FG setting ||| 帧生成模式\n默认跟随游戏的 DLSS FG 设置
List of FGs reported by FFX SDK ||| FFX SDK 报告的帧生成列表
Enable reprojection ||| 启用重投影
Spoof ||| 伪装
Framerate ||| 帧率
Root Signatures ||| 根签名
FSR Common Settings ||| FSR 通用设置
FSR FG Settings ||| FSR 帧生成设置
XeFG Settings ||| XeFG 设置
DLSSG Settings ||| DLSSG 设置
Flip Meter Settings ||| 翻转计量设置
Reprojection Settings ||| 重投影设置
OptiFG Settings ||| OptiFG 设置
Nvngx FG replacement ||| Nvngx 帧生成替代
Only Generated ||| 仅生成帧
Frame Ahead\nNumber of frames ||| 领先帧数\n允许的帧数
'''


def _parse_dict(blob: str):
    out = {}
    for raw_line in blob.splitlines():
        line = raw_line.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if " ||| " not in line:
            continue
        key, val = line.split(" ||| ", 1)
        out[key] = val
    return out


TRANSLATIONS = _parse_dict(_DICT_BLOB)


# ----------------------------------------------------------------------------
# 2. Character set for the font subset (ASCII + punctuation + used CJK only)
# ----------------------------------------------------------------------------
EXTRA_PUNCT = "，。、；：？！“”‘’（）《》【】—…·～％＋－×÷≤≥°℃「」『』〈〉·"


def build_charset() -> str:
    chars = set(chr(c) for c in range(0x20, 0x7F))  # printable ASCII
    chars.update(EXTRA_PUNCT)
    chars.update(ch for ch in SIGNATURE)
    for val in TRANSLATIONS.values():
        chars.update(ch for ch in val)
    return "".join(sorted(ch for ch in chars if ch.strip() or ch == " "))


def emit_codepoints(path: Path):
    chars = sorted(set(build_charset()))
    lines = ["U+0020-007E", "U+00A0-00FF"]
    for ch in chars:
        cp = ord(ch)
        if 0x20 <= cp <= 0x7E or 0xA0 <= cp <= 0xFF:
            continue
        lines.append(f"U+{cp:04X}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(lines)


# ----------------------------------------------------------------------------
# C++ source helpers
# ----------------------------------------------------------------------------
def mask_code(text: str) -> str:
    """Return a same-length copy where comments and literals are blanked out."""
    out = list(text)
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c == "/" and i + 1 < n and text[i + 1] == "/":
            while i < n and text[i] != "\n":
                out[i] = " "
                i += 1
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "*":
            out[i] = out[i + 1] = " "
            i += 2
            while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                if text[i] != "\n":
                    out[i] = " "
                i += 1
            if i + 1 < n:
                out[i] = out[i + 1] = " "
                i += 2
            continue
        if c == '"':
            out[i] = " "
            i += 1
            while i < n:
                if text[i] == "\\":
                    out[i] = " "
                    if i + 1 < n:
                        out[i + 1] = " "
                    i += 2
                    continue
                if text[i] == '"':
                    out[i] = " "
                    i += 1
                    break
                if text[i] != "\n":
                    out[i] = " "
                i += 1
            continue
        if c == "'":
            out[i] = " "
            i += 1
            while i < n:
                if text[i] == "\\":
                    out[i] = " "
                    if i + 1 < n:
                        out[i + 1] = " "
                    i += 2
                    continue
                if text[i] == "'":
                    out[i] = " "
                    i += 1
                    break
                if text[i] != "\n":
                    out[i] = " "
                i += 1
            continue
        i += 1
    return "".join(out)


def find_block_end(masked: str, open_idx: int) -> int:
    depth = 0
    for i in range(open_idx, len(masked)):
        if masked[i] == "{":
            depth += 1
        elif masked[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    return -1


LITERAL_RE = re.compile(r'"((?:[^"\\]|\\.)*)"')


def translate_literal(inner: str):
    """Translate one literal body, keeping a trailing ##ID untouched."""
    vis, sep, idpart = inner.partition("##")
    key = vis.strip()
    if not key:
        return None

    trail_esc = ""
    lookup = key
    if lookup not in TRANSLATIONS:
        # dictionary keys normally drop the trailing line break kept in source
        while lookup.endswith("\\n"):
            trail_esc = "\\n" + trail_esc
            lookup = lookup[:-2]
            if lookup in TRANSLATIONS:
                break

    if lookup not in TRANSLATIONS:
        return None

    lead = vis[: len(vis) - len(vis.lstrip())]
    trail = vis[len(vis.rstrip()):]
    return f'"{lead}{TRANSLATIONS[lookup]}{trail}{trail_esc}{sep}{idpart}"'


def literal_run_at(text: str, pos: int):
    """Match one or more adjacent literals (whitespace separated)."""
    m = re.compile(r'[ \t]*\r?\n?[ \t]*"((?:[^"\\]|\\.)*)"').match(text, pos)
    if not m:
        return None
    parts = [m.group(1)]
    end = m.end()
    while True:
        m2 = re.compile(r'[ \t]*\r?\n?[ \t]*"((?:[^"\\]|\\.)*)"').match(text, end)
        if not m2:
            break
        parts.append(m2.group(1))
        end = m2.end()
    return "".join(parts), end


if "--emit-codepoints" in sys.argv:
    idx = sys.argv.index("--emit-codepoints")
    out_path = Path(sys.argv[idx + 1]) if len(sys.argv) > idx + 1 else Path("zh_codepoints.txt")
    total = emit_codepoints(out_path)
    print(f"Wrote {total} codepoint entries to {out_path}")
    print(f"Charset size: {len(build_charset())} characters, {len(TRANSLATIONS)} dictionary entries")
    sys.exit(0)

# ----------------------------------------------------------------------------
# 3. Enforce /utf-8 globally (ItemDefinitionGroup covers every ClCompile item)
# ----------------------------------------------------------------------------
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
    if re.search(r"<ClCompile>\s*<AdditionalOptions>[^<]*/utf-8", txt):
        log(f"Already has /utf-8: {vp}")
        continue
    if "</Project>" not in txt:
        log(f"WARN: No </Project> found in {vp}")
        continue
    new_txt = txt.replace("</Project>", UTF8_DEF_BLOCK + "</Project>", 1)
    vp.write_text(new_txt, encoding="utf-8")
    log(f"Injected global /utf-8 ItemDefinitionGroup into {vp}")

# ----------------------------------------------------------------------------
# 4. Embedded font header
# ----------------------------------------------------------------------------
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
log(f"Subset font size: {len(font_bytes)} bytes ({len(font_bytes) / 1048576:.2f} MB)")

header_path = menu_dir / "zh_font_data.h"
hex_lines = []
for i in range(0, len(font_bytes), 16):
    chunk = font_bytes[i:i + 16]
    hex_lines.append("    " + ", ".join(f"0x{b:02X}" for b in chunk) + ",")

header_content = (
    "// Embedded Noto Sans SC subset (SIL Open Font License 1.1 - free for commercial & non-commercial use)\n"
    "// Generated by patch_zh_cn.py, subset covers ASCII + used CJK only\n"
    "#pragma once\n"
    "static const unsigned char _zh_noto_sans_sc_ttf[] = {\n"
    + "\n".join(hex_lines)
    + "\n};\n"
)
header_path.write_text(header_content, encoding="utf-8")
log(f"Generated {header_path} ({len(font_bytes)} bytes, OFL-1.1 Noto Sans SC)")

# ----------------------------------------------------------------------------
# 5. Font injection into MenuCommon::Init, next to the real font setup block
# ----------------------------------------------------------------------------
ZH_FONT_SNIPPET = '''
// --- [ZH-CN Embedded OFL-1.1 Font Injection] ---
{
    ImGuiIO& _zh_io = ImGui::GetIO();
    static const ImWchar _zh_ranges[] = {
        0x0020, 0x00FF, // Basic Latin + Latin-1 Supplement
        0x2000, 0x206F, // General Punctuation
        0x3000, 0x30FF, // CJK Symbols and Punctuation + Kana
        0x4E00, 0x9FFF, // CJK Unified Ideographs
        0xFF00, 0xFFEF, // Halfwidth and Fullwidth Forms
        0
    };
    ImFontConfig _zh_cfg;
    _zh_cfg.PixelSnapH = true;
    _zh_cfg.FontDataOwnedByAtlas = false;
    if (_zh_io.Fonts->Fonts.empty())
    {
        // No font yet (UseHQFont off): the subset becomes the default font
        _zh_cfg.MergeMode = false;
        _zh_io.FontDefault = _zh_io.Fonts->AddFontFromMemoryTTF(
            (void*) _zh_noto_sans_sc_ttf, (int) sizeof(_zh_noto_sans_sc_ttf), fontSize, &_zh_cfg, _zh_ranges);
    }
    else
    {
        // Merge into the menu font so Latin stays on the original face
        _zh_cfg.MergeMode = true;
        _zh_io.Fonts->AddFontFromMemoryTTF((void*) _zh_noto_sans_sc_ttf,
                                           (int) sizeof(_zh_noto_sans_sc_ttf), fontSize, &_zh_cfg, _zh_ranges);
    }
}
// --- [/ZH-CN Embedded OFL-1.1 Font Injection] ---
'''

font_patched = False
init_cpp = menu_dir / "menu_common.cpp"
if init_cpp.exists():
    txt = init_cpp.read_text(encoding="utf-8", errors="replace")
    if "[ZH-CN Embedded OFL-1.1 Font Injection]" in txt:
        log("Font already patched in menu_common.cpp")
        font_patched = True
    else:
        masked = mask_code(txt)
        anchor = None
        for m in re.finditer(r"if\s*\(\s*io\.Fonts->Fonts\.empty\(\)", masked):
            anchor = m
            break
        if anchor is None:
            log("WARN: could not find 'io.Fonts->Fonts.empty()' font init block")
        else:
            brace = masked.find("{", anchor.end())
            end = find_block_end(masked, brace) if brace != -1 else -1
            if end == -1:
                log("WARN: could not brace-match the font init block")
            else:
                # insert after the closing brace, on its own lines
                insert_at = end + 1
                line_end = txt.find("\n", insert_at)
                if line_end == -1:
                    line_end = insert_at
                new_txt = txt[:line_end + 1] + ZH_FONT_SNIPPET + txt[line_end + 1:]
                # include the header right after pch.h (or at the top)
                m_pch = re.search(r'^[ \t]*#include\s+"pch\.h"[^\n]*\n', new_txt, re.MULTILINE)
                inc_pos = m_pch.end() if m_pch else 0
                new_txt = new_txt[:inc_pos] + '#include "zh_font_data.h"\n' + new_txt[inc_pos:]
                init_cpp.write_text(new_txt, encoding="utf-8")
                log("Injected embedded OFL-1.1 NotoSansSC loader into MenuCommon::Init "
                    "(after the UseHQFont font block, so it also runs without a custom font)")
                font_patched = True

if not font_patched:
    log("WARN: font injection failed")

# ----------------------------------------------------------------------------
# 6. Signature line at the top of the main (Insert) panel
# ----------------------------------------------------------------------------
signed_ok = False
if init_cpp.exists():
    txt = init_cpp.read_text(encoding="utf-8", errors="replace")
    if SIGNATURE in txt:
        log("Signature already present in menu_common.cpp")
        signed_ok = True
    else:
        m = re.search(r"^([ \t]*)RenderMainMenuHeaderMessages\(ctx\);[ \t]*$", txt, re.MULTILINE)
        if m:
            indent = m.group(1)
            insert_at = m.start()
            # keep a comment that describes the call below the signature block
            if m.start() > 0:
                prev_start = txt.rfind("\n", 0, m.start() - 1) + 1
                prev_line = txt[prev_start:m.start() - 1].strip()
                if prev_line.startswith("//"):
                    insert_at = prev_start
            block = (
                f"{indent}// --- [ZH-CN Signature] ---\n"
                f'{indent}ImGui::PushStyleColor(ImGuiCol_Text, ImVec4(1.00f, 0.78f, 0.29f, 1.00f));\n'
                f'{indent}ImGui::TextWrapped("{SIGNATURE}");\n'
                f"{indent}ImGui::PopStyleColor();\n"
                f"{indent}ImGui::Spacing();\n"
                f"\n"
            )
            txt = txt[:insert_at] + block + txt[insert_at:]
            init_cpp.write_text(txt, encoding="utf-8")
            log("Inserted ZH-CN signature line above the main panel header messages")
            signed_ok = True
        else:
            log("WARN: could not find RenderMainMenuHeaderMessages(ctx); call for signature")

# ----------------------------------------------------------------------------
# 7. Translate display literals in every menu/*.cpp
# ----------------------------------------------------------------------------
DISPLAY_FUNCS = [
    "ImGui::Text", "ImGui::TextWrapped", "ImGui::TextColored", "ImGui::TextDisabled",
    "ImGui::BulletText", "ImGui::Checkbox", "ImGui::Button", "ImGui::SmallButton",
    "ImGui::CollapsingHeader", "ImGui::TreeNodeEx", "ImGui::TreeNode", "ImGui::BeginCombo",
    "ImGui::Selectable", "ImGui::SetTooltip", "ImGui::MenuItem", "ImGui::RadioButton",
    "ImGui::SliderFloat", "ImGui::SliderInt", "ImGui::InputInt", "ImGui::InputFloat",
    "ImGui::BeginTabItem", "ImGui::Combo", "ImGui::SeparatorText", "ImGui::Begin",
    "SectionTitle", "ShowTooltip",
]
DISPLAY_RE = re.compile(r"(?:" + "|".join(re.escape(f) for f in DISPLAY_FUNCS) + r")\s*\(")


def translate_display_calls(text: str):
    edits = []
    masked = mask_code(text)
    for m in DISPLAY_RE.finditer(text):
        # skip matches that live inside comments or string literals
        if masked[m.start()] == " ":
            continue
        parsed = literal_run_at(text, m.end())
        if not parsed:
            continue
        inner, end = parsed
        repl = translate_literal(inner)
        if repl is None:
            continue
        edits.append((m.end(), end, repl))
    for start, end, repl in reversed(edits):
        text = text[:start] + repl + text[end:]
    return text, len(edits)


def translate_table_region(text: str, anchor_re: str, columns):
    """Translate selected literal columns inside a table-like initializer."""
    m = re.search(anchor_re, text)
    if not m:
        return text, 0
    masked = mask_code(text)
    brace = masked.find("{", m.end())
    if brace == -1:
        return text, 0
    end = find_block_end(masked, brace)
    if end == -1:
        return text, 0
    region = text[brace:end]
    count = 0
    out = []
    last = 0
    idx = 0
    for lm in LITERAL_RE.finditer(region):
        # count literals per row: reset on each '{' of an entry
        row_start = region.rfind("{", 0, lm.start())
        prior = len(LITERAL_RE.findall(region[row_start:lm.start()]))
        if prior not in columns:
            continue
        repl = translate_literal(lm.group(1))
        if repl is None:
            continue
        out.append(region[last:lm.start()])
        out.append(repl)
        last = lm.end()
        count += 1
    out.append(region[last:])
    return text[:brace] + "".join(out) + text[end:], count


all_cpp = sorted(menu_dir.glob("*.cpp"))
total_replaced = 0
for cpp in all_cpp:
    txt = cpp.read_text(encoding="utf-8", errors="replace")
    new_txt, n = translate_display_calls(txt)
    total_replaced += n

    # tab labels ("Custom", "Upscaling", ...) and MenuBox tab/name columns
    new_txt, n2 = translate_table_region(new_txt, r"static const Tab tabs\[\]\s*=", {1})
    new_txt, n3 = translate_table_region(new_txt, r"static const MenuBox boxes\[\]\s*=", {1, 2})
    total_replaced += n2 + n3

    # `const auto saveLabel = "..."` style single-literal labels
    def label_assign(mo):
        repl = translate_literal(mo.group(2))
        return (mo.group(1) + repl) if repl else mo.group(0)

    new_txt = re.sub(r'(const auto \w+Label\s*=\s*)"((?:[^"\\]|\\.)*)"', label_assign, new_txt)
    # programmatic tab switch target must match the translated tab label
    new_txt = re.sub(r'(requestedMenuTab\s*=\s*)"((?:[^"\\]|\\.)*)"', label_assign, new_txt)

    if new_txt != txt:
        cpp.write_text(new_txt, encoding="utf-8")
        log(f"Translated {n + n2 + n3} UI strings in {cpp.name}")

log(f"Dictionary entries: {len(TRANSLATIONS)}, display substitutions: {total_replaced}")
log(f"font_patched={font_patched}, signature={signed_ok}")
Path("patch_report.txt").write_text("\n".join(REPORT), encoding="utf-8")
