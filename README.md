# Steam Big Picture Control Center (Windows 10 / 11)

Aplicação **independente** (sem Decky Loader, Millennium ou qualquer outro loader) que injeta uma aba nativa de **Áudio, Vídeo e Bluetooth** diretamente no **Menu Rápido (Quick Access Menu)** do **Steam Big Picture** no Windows.

## Como funciona

1. **Integração Direta via CEF (`backend/cef_injector.py`)**:
   - Ativa o depurador local do Steam criando o arquivo vazio `.cef-enable-remote-debugging` na pasta do Steam.
   - Um daemon Python local monitora `http://127.0.0.1:8080/json` (Chrome DevTools Protocol do Steam), detecta a janela `QuickAccess` do Big Picture e injeta automaticamente a aba e o painel de controle (com reconexão/reinjeção automática se o Steam reiniciar).
2. **Backend Nativo Windows (`backend/services/`)**:
   - **Áudio (`audio.py`)**: Volume master, mudo, troca instantânea do dispositivo de saída padrão (via COM `IPolicyConfig`) e mixer de volume por aplicativo (jogos, Discord, Spotify, etc.).
   - **Vídeo (`video.py`)**: Alternância de modo de projeção (`Apenas Tela PC`, `Duplicar`, `Estender`, `Apenas TV / Externa`), seleção de monitor, troca de resolução e taxa de atualização (Hz) via Win32 `ChangeDisplaySettingsExW`, toggle de HDR (`DisplayConfig`) e brilho (WMI).
   - **Bluetooth (`bluetooth.py`)**: Ligar/desligar rádio Bluetooth (WinRT), listar dispositivos pareados com nível de bateria, conectar/desconectar e escanear/parear novos dispositivos.
3. **Interface 100% Navegável por Controle (`frontend/injector.js`, `frontend/panel.css`)**:
   - Visual nativo do Steam Big Picture.
   - `LB` / `RB` troca entre **Áudio**, **Vídeo** e **Bluetooth**.
   - `D-Pad ▲ / ▼` navega entre os controles.
   - `D-Pad ◄ / ►` ajusta sliders (Volume, Brilho) ou alterna opções (Resolução, Hz, Projeção).
   - `A` confirma / ativa toggles / troca dispositivo; `B` fecha o painel.

## Instalação Rápida no Windows 10 / 11

Abra o PowerShell na pasta do projeto:

```powershell
# Instalação padrão
.\scripts\install_windows.ps1

# Ou com inicialização automática ao ligar o Windows
.\scripts\install_windows.ps1 -Autostart
```

Depois:
1. **Reinicie o Steam** completamente (clique com o botão direito no ícone da bandeja -> Sair -> abra o Steam novamente).
2. Inicie o daemon:
   ```powershell
   .\.venv\Scripts\python.exe main.py
   ```
3. Abra o **Steam Big Picture** e aperte `Xbox + A` / `Guide + A` (ou `Ctrl + 2`) para abrir o Menu Rápido — o ícone de **Controle do Sistema** aparecerá na barra lateral direita!

## Prévia no Navegador (Modo Simulação)

Você pode testar a interface fora do Steam a qualquer momento:

```bash
python main.py --mock --no-injector
```

E acessar `http://127.0.0.1:13847/preview`.

## Estrutura do Projeto

```text
steam-bigpicture-control/
├── main.py                      # Ponto de entrada do daemon + servidor local
├── requirements.txt             # Dependências Python (Windows + core async)
├── backend/
│   ├── config.py                # Configuração e detecção do Steam no Registro
│   ├── cef_injector.py          # Injetor CEF independente (Chrome DevTools Protocol)
│   ├── server.py                # Servidor HTTP/REST local (porta 13847) com CORS
│   └── services/
│       ├── audio.py             # Core Audio + IPolicyConfig + Mixer por app
│       ├── video.py             # Win32 DisplaySettings + HDR + DisplaySwitch + WMI
│       └── bluetooth.py         # WinRT Radio + PnP Battery + Scan/Pair
├── frontend/
│   ├── injector.js              # Montagem na barra do QAM + navegação por controle
│   ├── panel.css                # Tema escuro nativo Steam Big Picture
│   └── preview.html             # Simulador interativo do Menu Rápido
├── scripts/
│   ├── install_windows.ps1      # Instalador Windows + Autostart opcional
│   └── uninstall_windows.ps1    # Remove tarefa agendada
└── tests/
    └── test_api_and_injector.py # Testes automatizados da API e do injetor CEF
```
