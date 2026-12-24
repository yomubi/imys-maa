# Third-Party Notices / 第三方声明

`imys-maa` 仓库内由本项目作者编写的代码与配置按 MIT 许可证发布（见 [LICENSE](LICENSE)）。
本 MIT 许可不适用于下列第三方组件、第三方二进制以及来自游戏的截图/模板素材；
它们分别适用自己的许可证。发布包（Release zip）内的 `LICENSE`、`THIRD_PARTY_NOTICES.md`
与 `licenses/` 目录随包分发。

## MaaFramework（LGPL-3.0）

- 上游项目：<https://github.com/MaaXYZ/MaaFramework>
- Python 包：`MaaFw==6.0.0`（见 `requirements.txt`）
- 发布包内相关组件：`MaaFramework.dll`、`MaaUtils.dll`、`MaaToolkit.dll`、
  `MaaAdbControlUnit.dll`、`MaaWin32ControlUnit.dll`、`MaaAgentClient.dll`、
  `MaaAgentServer.dll`、`MaaCustomControlUnit.dll`、`MaaRecordControlUnit.dll`、
  `MaaReplayControlUnit.dll`、`MaaGamepadControlUnit.dll`、`MaaFramework.Binding*.dll`、
  `libs/MaaAgentBinary/` 下的 minitouch/maatouch/minicap 等，以及对应的原生依赖
  （`onnxruntime_maa.dll`、`opencv_world4_maa.dll`、`webgpu_dawn_maa.dll`、
  `fastdeploy_ppocr_maa.dll` 等）。实际以发布包文件为准。
- 许可证：LGPL-3.0。全文见 [licenses/LGPL-3.0-MaaFramework.md](licenses/LGPL-3.0-MaaFramework.md)
  （另见 [licenses/GPL-3.0.txt](licenses/GPL-3.0.txt)）。
- 对应源码：<https://github.com/MaaXYZ/MaaFramework>（`MaaFw==6.0.0` 对应上游发布版本）。

## MFAAvalonia（GPL-3.0）

- 上游项目：<https://github.com/MaaXYZ/MFAAvalonia>
- 发布包内相关组件：`MFAAvalonia.exe`、`MFAAvalonia.dll`、`MFAAvalonia.Core.dll`、
  `libs/` 下的 Avalonia/.NET 依赖及其他随其发布的 DLL。
- 许可证：GPL-3.0。全文见 [licenses/GPL-3.0.txt](licenses/GPL-3.0.txt)。
- 对应源码：<https://github.com/MaaXYZ/MFAAvalonia>（以 MFAAvalonia 上游对应发行版本为准）。

## Microsoft DirectML

- 文件：`runtimes/win-x64/native/DirectML.dll` 及其配套的 DirectX 组件（`dxcompiler.dll`、`dxil.dll`）。
- 说明：MaaFramework 的 Windows GPU 加速依赖 Microsoft 提供的独立组件 DirectML；
  DirectML 并非 MaaFramework 的开源部分，也不受 LGPL-3.0 约束。
- 许可与文档：<https://learn.microsoft.com/en-us/windows/ai/directml/>

## 其他随 MFAAvalonia 分发的 .NET 库

发布包 `libs/` 内还包含 MFAAvalonia 的常规依赖（例如 Avalonia、SkiaSharp、
Newtonsoft.Json、Serilog、SharpCompress、SharpDX、CommunityToolkit.Mvvm、
Microsoft.Extensions.*、SkiaSharp/HarfBuzz 原生库等），各库版权归其原作者所有，
并适用各自的开源许可证；具体程序集与版本可在发布包的 `MFAAvalonia.deps.json`
及 `libs/` 中查看，许可证文本见各项目上游仓库。

## 游戏素材与商标

`assets/resource/image/template/` 下的截图模板来自《あいりすミスティリア》游戏画面，
版权归游戏版权方/运营方所有，仅用于图像识别自动化，不代表本项目对其主张任何权利。
本项目与游戏官方无任何关联。
