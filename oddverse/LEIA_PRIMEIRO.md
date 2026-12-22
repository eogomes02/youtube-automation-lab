# ODDVERSE IA V3 — Corrigido para vídeos de 60+ segundos

**Canal:** ODDVERSE — curiosidades científicas e cenários impossíveis (em inglês, público geral).

**O que mudou a partir do MP4 enviado:**
- O arquivo anterior tinha ~34,9 s, 30 FPS e som AAC **96.000 Hz mono**. A faixa de áudio existia no arquivo, mas a taxa não era ideal para compatibilidade.
- V3 tem **12 cenas, 249 palavras, roteiro mais longo**; um teste local de 91,2 segundos passou com voz provisória.
- O vídeo FINAL usa **30 FPS** e 1080 x 1920, 12 cenas, animações extras de cidades, gravidade, latitude, planetas e efeitos de entrada/saída.
- **Áudio AAC 48.000 Hz ESTÉREO**, com volume padronizado, música sintética baixa e narração neural Kokoro-ONNX.
- Checagem automática de tamanho, duração, presença de trilha de áudio, codec, canais, taxa de amostragem e volume. Falhando a voz ou ficando abaixo de 62 s, o gerador NÃO dá o vídeo como válido.
- Você recebe **NARRACAO_KOKORO.wav** além do MP4, para testar o som separadamente.

## Apenas três passos

**1.** Instale Python 3.11 (64 bits, opção "py launcher") e FFmpeg, se ainda não tiver.

- Python: https://www.python.org/downloads/
- FFmpeg: no PowerShell `winget install --id Gyan.FFmpeg -e`
- eSpeak NG: `winget install --id eSpeak-NG.eSpeak-NG -e` (necessário à conversão fonética do Kokoro).

Feche e reabra o Terminal depois da instalação. Para conferir, digite `ffmpeg -version` e `py -3.11 --version`.

**2.** Extraia o ZIP completamente; abra a pasta **automacao** e dê dois cliques em `INICIAR_TUDO_WINDOWS.bat`.

O inicializador configura os pacotes Python, baixa Kokoro-ONNX INT8 e vozes (primeira vez requer internet), gera teste de áudio, renderiza o Short e verifica se **não ficou mudo**. Na primeira execução, o download do modelo usa o repositório oficial e requer conexão. GPU AMD **não é necessária** para este motor (funciona com CPU).

**3.** Abra `saida/EP01_TERRA_PAROU_80S.mp4`, assista completo e confirme áudio/legendas. Se não escutar, abra também `saida/NARRACAO_KOKORO.wav` no VLC. Se o WAV tocar e o MP4 não, o problema pode estar no player/codec. Não publique sem ouvir.

Título, descrição e comentário: `publicacao/METADADOS_EP01_EN.txt`.

## O que é prévia e o que é final

- `previews/DEMO_COM_VOZ_ROBO_NAO_PUBLICAR.mp4` **é só DEMO**, em 360x640 / 24 FPS, com voz robótica de laboratório. NÃO publique.
- O arquivo gerado pelo `INICIAR_TUDO_WINDOWS.bat` será **EP01_TERRA_PAROU_80S.mp4** em **1080x1920 / 30 FPS** com a voz neural Kokoro, se a instalação funcionar.
- Não é um vídeo cinematográfico feito por modelo de difusão. É uma primeira solução de **motion graphics** automatizados, sem material de terceiros, capaz de ser executada sem assinatura paga.

## Alternativas

- Se preferir primeiro ouvir a IA: `02_TESTAR_NARRACAO_WINDOWS.bat`.
- Gerar vídeo padrão: `03_GERAR_SHORT_80S_WINDOWS.bat`.
- Trocar para voz masculina: `04_GERAR_VOZ_MASCULINA_WINDOWS.bat`.
- A opção `05_PREVIA_ROBOTICA_SOMENTE_TESTE.bat` não serve como produção final.

## Se falhar

- `No module named kokoro_onnx`: volte a executar `01_INSTALAR_WINDOWS.bat`.
- Falha de espeak/phonemizer: instale eSpeak NG acima e reabra o programa.
- `Download failed`, `HTTP 403`, `Timed out`: confira acesso ao GitHub; modelo: https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.1 (copie `kokoro-v1.0.int8.onnx` e `voices-v1.0.bin` para `modelos`).
- Se a voz estiver muito acelerada: no arquivo `automacao/motor.py`, altere `speed=0.98` para `speed=0.93` e execute novamente (a duração também mudará).
- Se a exportação não passar na verificação, copie as últimas linhas de erro. O vídeo antigo não deve ser publicado.

## Licenças, direitos e monetização

- Trilha criada programaticamente, sem samples de terceiros.
- YouTube Shorts podem ter até 3 minutos, mas reivindicações de direitos autorais em Shorts com mais de 1 minuto podem bloquear a publicação: https://support.google.com/youtube/answer/15424877?hl=en
- Modelo Kokoro: https://github.com/thewh1teagle/kokoro-onnx
- Roteiro hipotético baseado na velocidade equatorial documentada pela NASA: https://imagine.gsfc.nasa.gov/ask_astro/earth.html
- Publicação final exige revisão humana de precisão, imagem, voz, legendas e configurações de IA. Vídeos feitos por IA não têm monetização garantida.

