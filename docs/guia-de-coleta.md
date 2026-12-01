# Guia para preencher o relatório

Copie apenas os valores pedidos para `templates/report.json`. Os comandos são executados localmente; não envie a saída completa de diagnósticos, porque ela pode conter identificadores do computador.

## Windows

Abra PowerShell e consulte os campos de CPU, Windows e memória:

```powershell
Get-CimInstance Win32_Processor | Select-Object Manufacturer, Name, NumberOfCores, NumberOfLogicalProcessors
Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, OSArchitecture, TotalVisibleMemorySize
Get-CimInstance Win32_VideoController | Select-Object Name, DriverVersion, VideoProcessor
```

Use o modelo completo da GPU e a versão do driver mostrados pelo `dxdiag` ou pelo painel do fabricante. O `AdapterRAM` do CIM pode estar truncado em algumas GPUs; não o use como fonte única para memória gráfica. Para D3D12, informe a API/feature level somente se o harness ou a ferramenta do fabricante os reportar.

## Android

Com o aparelho conectado ao ADB, estes campos ajudam a preencher o sistema, ABI e SoC:

```powershell
adb shell getprop ro.product.model
adb shell getprop ro.soc.model
adb shell getprop ro.build.version.release
adb shell getprop ro.build.version.sdk
adb shell getprop ro.product.cpu.abi
```

Preencha a GPU, o driver Vulkan e a versão Vulkan a partir da tela de diagnóstico do app/harness usado na execução. Use o nome de GPU reportado pelo dispositivo, não deduza o modelo apenas pelo SoC. Para Android, normalmente o tipo de memória gráfica é `unified`.

## Métricas de uma execução

Registre cenário, resolução, duração e estágio alcançado. Quando o harness disponibilizar, inclua FPS médio, 1% low, frame times p50/p95/p99, CPU/GPU e memória do processo. Não estime valores que não foram medidos. Se não houver métrica, deixe o campo opcional de fora.

O estágio `first_frame` só significa que o harness ou aplicativo apresentou um quadro; não significa que o jogo carregou. Use `steady_state` apenas para uma execução sustentada e reproduzível.

## Limpeza antes do PR

- Não anexe `dxdiag.txt`, `logcat` completo, tombstones, capturas de tela ou relatórios integrais de sistema.
- Remova número de série, IMEI, Android ID, MAC, IP, e-mail, caminhos locais e nomes de usuário.
- Não inclua código, endereços/argumentos de funções, dumps, shaders, texturas, saves ou binários do jogo.
- Confira que a conta que abre o PR é a dona da pasta no caminho.
