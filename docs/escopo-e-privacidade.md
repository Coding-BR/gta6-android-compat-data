# Escopo, utilidade e privacidade

## O que a coleta responde

Cada relatório descreve uma combinação de CPU, GPU, driver, memória e API gráfica, além do cenário e resultado. Com muitas máquinas, será possível agrupar falhas por GPU/driver, comparar D3D12 e Vulkan, separar limites de CPU/GPU/memória e avaliar se uma mudança no harness alterou os tempos. O perfil de hardware é obrigatório antes de aceitar uma execução.

Para o problema observado de 10–14 FPS no PC, uma medição isolada não identifica a causa. A combinação de CPU, RX 9060, driver, API, resolução, frame times, uso de CPU/GPU, memória e estado térmico fornece evidência para testar gargalos. Uma comparação só é forte se o cenário, a build do harness, as configurações e a duração forem comparáveis.

## O que a coleta não responde

O projeto ainda não coletou execução real do jogo nem chamadas guest em funcionamento. Os dados já disponíveis são metadados PE, varreduras estáticas de instruções e fixtures sintéticas executadas em ARM64. Assim, não existe hoje um trace dinâmico que permita dizer quais chamadas, argumentos ou caminhos de inicialização o jogo usa.

Os relatórios públicos não devem incluir traces por função, argumentos de chamadas, dumps de memória, disassembly, executáveis, bibliotecas, shaders, texturas, saves ou qualquer outro conteúdo do jogo. Além do risco de expor material proprietário ou dados privados, esses artefatos não são necessários para comparar hardware e drivers. Se for necessário estudar comportamento interno em uma sessão autorizada, os dados devem permanecer locais e ser reduzidos a conclusões agregadas e não proprietárias antes de qualquer compartilhamento.

## Campos obrigatórios antes do envio

- Sistema operacional e arquitetura.
- Fabricante, modelo e contagem de núcleos da CPU.
- Fabricante e modelo da GPU, versão do driver e API/versão gráfica.
- RAM total e tipo de memória gráfica: dedicada, compartilhada ou unificada.
- Revisão do projeto/harness, cenário, estágio alcançado e resultado.

Quando uma informação não puder ser obtida, não invente um valor. Explique a limitação em `notes` e abra uma discussão para ajustar o schema antes de enviar medições incompletas.

## Privacidade e moderação

Não envie número de série, IMEI, Android ID, endereço MAC, nome de usuário do Windows, caminhos locais, endereço IP, e-mail, tokens, capturas de tela com dados pessoais ou logs brutos. O login público do GitHub é o identificador de autoria e também organiza a pasta. Não use o nome civil.

O arquivo tem limite de 64 KiB e só aceita os campos do schema. `notes` deve ser curto e sem dados pessoais. Um PR pode conter vários relatórios, mas todos precisam pertencer ao mesmo autor do PR; para outra pessoa, ela deve abrir seu próprio PR.

## Interpretação

Uma correlação entre um driver e uma falha orienta a próxima reprodução, mas não prova causalidade. Resultados de PC e Android também não são diretamente equivalentes: hardware, runtime e API diferem. Armazene o `scenario_id`, revisão do projeto e configurações para permitir comparação controlada.
