# Setup mínimo — Under The Click

## Configuração inicial (uma vez)
1. Criar/entrar na Conta Google: https://www.youtube.com/account
2. Criar canal chamado **Under The Click** e procurar um @ disponível. NÃO assumir que @UnderTheClick está livre.
3. Abrir YouTube Studio → Personalização. Subir `01_Identidade/perfil_800x800.png` e `01_Identidade/banner_youtube_2560x1440.png`.
4. Colar `CHANNEL ABOUT` de `02_Roteiros/Metadados_EP01_EN.txt` na descrição do canal.
5. Ativar autenticação em duas etapas: https://myaccount.google.com/security
6. Verificar telefone e recursos intermediários/avançados em Studio → Configurações → Canal → Qualificação para recursos.
7. Criar playlists: **Digital Traps**, **Privacy Explained**, **Internet Psychology**, **Cybersecurity Basics**.
8. Instalar Python 3.11 (Windows) com 'Add Python to PATH'; instalar FFmpeg no PATH: https://ffmpeg.org/download.html (ou via `winget install Gyan.FFmpeg`).
9. Executar `04_Automacao/INICIAR_WINDOWS.bat` (instala dependências e cria primeiro Short). Primeira vez exige conexão e downloads de modelo Kokoro. Usar CPU para evitar depender de ROCm/AMD.

## Publicação de cada vídeo (até o pipeline de API ser aprovado)
1. Assistir ao MP4 gerado, checar áudio, texto, legenda, fact-check e se as cenas são realmente fictícias.
2. Studio → Criar → Enviar vídeos → escolher o MP4 final.
3. Colar título/descrição em inglês de `Metadados_EP01_EN.txt`; usar `thumbnail_ep01_1280x720.png` no longo.
4. Definir idioma English e público 'Not made for kids' **se isso corresponder ao público real**.
5. Em uso de IA, informar quando houver cenas significativamente alteradas e realistas; gráfico vetorial fantasioso por si só não requer rótulo. Seguir a orientação vigente.
6. Conferir direitos musicais, legenda, links e prévia; colocar primeiro como **Não listado** para revisão final.
7. Programar publicação no Studio; 1 longo + 2 Shorts por semana, de modo consistente. Começar com teste em horário de interesse do público US, depois ajustar no Analytics.
8. Quando o vídeo longo estiver público ou não listado, adicionar como Vídeo relacionado ao Short (requer recursos avançados).

## Acompanhamento semanal
- Vídeo longo: impressões, CTR por origem, retenção nos primeiros 30–60s, duração média, comentários, tempo total assistido.
- Shorts: mostrado no feed, percentual que escolhe assistir vs passar, retenção média, viewers engajados, links de vídeo relacionado.
- Nunca usar compras de views/inscritos nem uploads quase idênticos.
- Em 4 semanas, manter os temas/estruturas que funcionarem, testar outras abordagens para os que não funcionarem. Comparar amostras adequadas, sem transformar benchmarks de consultorias em regras oficiais.

## Fontes oficiais
- Upload e agendamento: https://support.google.com/youtube/answer/57407
- Política de conteúdo inautêntico: https://support.google.com/youtube/answer/1311392
- Transparência com IA: https://support.google.com/youtube/answer/14328491
- Mudanças 2027: https://support.google.com/youtube/answer/12843009
- API de upload: https://developers.google.com/youtube/v3/docs/videos/insert

**Limite real:** a instalação, aprovação do OAuth, criação da conta e publicação pública exigem sua intervenção/autorização. O kit não tem suas credenciais e não publica sozinho.

