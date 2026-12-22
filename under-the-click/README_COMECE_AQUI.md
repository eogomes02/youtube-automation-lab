# UNDER THE CLICK — kit operacional, versão inicial

**O que já está pronto:** logo, avatar, banner e thumbnail; roteiro original do episódio longo em inglês; três roteiros de Shorts em JSON; calendário de um mês; descrição do canal e do vídeo; prompts para gerar novos episódios; motor de vídeos com voz neural e edição vetorial automática em Python.

**O que NÃO foi feito:** não criei o canal nem vinculei conta Google; não publiquei vídeos; não gerei a versão neural final aqui, porque o ambiente de produção não tem os pesos Kokoro disponíveis. O modelo será baixado na primeira execução no seu PC. O MP4 demo é uma prova técnica com voz robótica de placeholder, **não um material final para postar**.

## Você executa o mínimo
1. Em Windows 11, instale Python 3.11 (marque Add to PATH): https://www.python.org/downloads/
2. Instale FFmpeg pelo terminal: `winget install --id Gyan.FFmpeg -e` e reabra o terminal.
3. Abra a pasta `04_Automacao`, execute `INICIAR_WINDOWS.bat` (primeira vez baixa bibliotecas e modelos; pode exigir bastante espaço). Isso gera `06_Previews/SHORT_01_FINAL.mp4` com voz neural Kokoro, edição, cartelas dinâmicas e legendas automáticas aproximadas.
4. Execute `GERAR_OUTROS_WINDOWS.bat` para os outros dois Shorts e o episódio longo. Dependendo do CPU e da conexão, o primeiro setup e a renderização longa podem demorar. Os MP4 gerados não dependem de gravação de câmera ou tela.
5. Crie o canal e suba as artes na pasta `01_Identidade`. Cole o About e metadados da pasta `02_Roteiros`.
6. Assista e revise os vídeos; corrija pronúncia, ortografia e sincronização das legendas se necessário. Consulte as fontes no roteiro para verificação factual e adicione a declaração de IA quando a política exigir.
7. Agende no YouTube Studio: 1 vídeo longo + 2 Shorts por semana. Consulte `03_Publicacao/Checklist_Configuracao_e_Upload.md`.

**Nota de qualidade:** o primeiro motor visual é um MVP automatizado de infográficos e motion graphics; não usa AI-video fotográfico. 100% dos elementos são produzidos por IA ou pelo pipeline automático, mas o vídeo precisa passar por inspeção editorial antes da publicação para atender a uma audiência exigente. Aprimorar variação visual é mais importante que aumentar o volume.

**Segurança financeira:** não comprar seguidores/views, não gastar com anúncios para crescer canal novo, não contratar planos de geração de vídeo antes dos testes iniciais. Não há garantias de crescimento ou receita. Se a publicação via API for adicionada, só depois de OAuth de sua conta e de entender a restrição de privacidade de projetos não auditados.

**Arquivos de apoio:** `03_Publicacao/Operacao_e_Monetizacao.md` descreve estratégia, receitas e métricas; `05_Fontes` contém links primários verificados.

