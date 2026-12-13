"""Entry point for Steam Big Picture Control Center daemon."""

from __future__ import annotations

import argparse
import asyncio
import logging
import signal
import sys
from pathlib import Path

from aiohttp import web

from backend.cef_injector import SteamCEFInjector
from backend.config import AppConfig, ensure_cef_debugging_enabled
from backend.server import create_app


def configure_logging(debug: bool = False) -> None:
    logging.basicConfig(
        level=logging.DEBUG if debug else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


def get_bundle_root() -> Path:
    """Return the resource root directory (supports PyInstaller --onefile bundles)."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


async def run_daemon(config: AppConfig, enable_cef_flag: bool = True, start_injector: bool = True) -> None:
    logger = logging.getLogger("sbpc")
    project_root = get_bundle_root()
    frontend_dir = project_root / "frontend"

    if enable_cef_flag and not config.mock_mode:
        ok, msg = ensure_cef_debugging_enabled()
        logger.info("Verificação CEF Steam: %s (%s)", "OK" if ok else "AVISO", msg)

    injector = SteamCEFInjector(config, frontend_dir) if start_injector else None
    app = create_app(config, frontend_dir, injector=injector)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, config.api_host, config.api_port)
    await site.start()

    logger.info("Servidor local ativo em %s (modo mock=%s)", config.api_base_url, config.mock_mode)
    logger.info("Prévia interativa no navegador: %s/preview", config.api_base_url)

    if injector:
        injector.start()

    stop_event = asyncio.Event()

    def _signal_handler() -> None:
        stop_event.set()

    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, _signal_handler)
        except NotImplementedError:
            # Windows event loop fallback
            pass

    try:
        await stop_event.wait()
    except (KeyboardInterrupt, asyncio.CancelledError):
        pass
    finally:
        logger.info("Encerrando Steam Big Picture Control Center...")
        if injector:
            await injector.stop()
        await runner.cleanup()


def main() -> None:
    parser = argparse.ArgumentParser(description="Steam Big Picture Control Center (Áudio, Vídeo e Bluetooth)")
    parser.add_argument("--port", type=int, default=13847, help="Porta do servidor local (padrão: 13847)")
    parser.add_argument("--cef-port", type=int, default=8080, help="Porta CEF Remote Debugging do Steam (padrão: 8080)")
    parser.add_argument("--mock", action="store_true", help="Executar com dados simulados (útil para testes)")
    parser.add_argument("--no-injector", action="store_true", help="Não conectar ao CEF do Steam (somente API/Preview)")
    parser.add_argument("--debug", action="store_true", help="Habilitar logs detalhados")
    args = parser.parse_args()

    configure_logging(debug=args.debug)
    config = AppConfig(
        api_port=args.port,
        cef_port=args.cef_port,
        mock_mode=args.mock or sys.platform != "win32",
    )
    try:
        asyncio.run(run_daemon(config, start_injector=not args.no_injector))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
