import argparse
import asyncio
import logging
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

logger = logging.getLogger("Launcher")


def setup_logging(debug: bool = False):
    level = logging.DEBUG if debug else logging.INFO
    fmt = "%(asctime)s [%(name)-14s] %(levelname)-8s %(message)s"
    handlers = [
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("server.log", mode="a", encoding="utf-8")
    ]
    logging.basicConfig(level=level, format=fmt, datefmt="%H:%M:%S", handlers=handlers)



async def run_servers(bind_host: str, server_ip: str, http_port: int, login_port: int, game_port: int):
    from src.game.database import db
    from src.network.login_server import start_login_server
    from src.network.game_server import start_game_server
    from src.network.http_server import start_http_server
    from src.network.udp_server import start_udp_server

    db_backend = "MySQL (Docker/Remote)" if db._using_mysql else "Local JSON file"

    print("=" * 60)
    print("  Raycity \033[38;2;55;118;171mPython\033[0m 1.325 Emulator (Ready to Play)")
    print("=" * 60)
    print(f"  * Public IP:       {server_ip}")
    print(f"  * Database:        {db_backend}")
    print(f"  * HTTP Port:       {http_port} (serverlist.xml)")
    print(f"  * Login Port:      {login_port} (TCP/UDP)")
    print(f"  * Game Port:       {game_port} (TCP/UDP)")
    print("=" * 60)

    try:
        http_srv = await start_http_server(bind_host, http_port)
    except OSError as e:
        logger.error("=" * 60)
        logger.error("Failed to bind HTTP server on %s:%d: %s", bind_host, http_port, e)
        logger.error("If running on Windows:")
        logger.error(" 1. Please Run as Administrator.")
        logger.error(" 2. Ensure Port 80 is not used by IIS, Skype, or Apache.")
        logger.error(" 3. Alternatively, run using Docker: 'docker compose up -d'.")
        logger.error("=" * 60)
        raise

    login_srv = await start_login_server(bind_host, login_port)
    game_srv = await start_game_server(bind_host, game_port)
    udp_login_transport, _udp_login = await start_udp_server(bind_host, login_port, "login")
    udp_game_transport, _udp_game = await start_udp_server(bind_host, game_port, "game")

    logger.info("All server services are ONLINE and waiting for Raycity client connections.")

    try:
        async with http_srv, login_srv, game_srv:
            await asyncio.gather(
                http_srv.serve_forever(),
                login_srv.serve_forever(),
                game_srv.serve_forever(),
            )
    finally:
        udp_login_transport.close()
        udp_game_transport.close()


def main():
    parser = argparse.ArgumentParser(description="Raycity Python 1.325 Emulator")
    parser.add_argument("--debug", action="store_true",
                        help="Enable debug logging")
    parser.add_argument("--host", default=os.environ.get("RAYCITY_BIND_HOST", "0.0.0.0"),
                        help="Interface to bind servers on (default: 0.0.0.0)")
    parser.add_argument("--ip", default=os.environ.get("RAYCITY_SERVER_IP", "127.0.0.1"),
                        help="Public IP address for clients to connect (default: 127.0.0.1)")
    parser.add_argument("--http-port", type=int, default=int(os.environ.get("RAYCITY_HTTP_PORT", "80")),
                        help="HTTP serverlist port (default: 80)")
    parser.add_argument("--login-port", type=int, default=int(os.environ.get("RAYCITY_LOGIN_PORT", "2180")),
                        help="Login server port (default: 2180)")
    parser.add_argument("--game-port", type=int, default=int(os.environ.get("RAYCITY_GAME_PORT", "2181")),
                        help="Game server port (default: 2181)")
    args = parser.parse_args()

    debug_enabled = args.debug or os.environ.get("RAYCITY_DEBUG", "0").strip().lower() in ("1", "true", "yes")
    setup_logging(debug_enabled)

    os.environ["RAYCITY_SERVER_IP"] = args.ip
    os.environ["RAYCITY_HTTP_PORT"] = str(args.http_port)
    os.environ["RAYCITY_LOGIN_PORT"] = str(args.login_port)
    os.environ["RAYCITY_GAME_PORT"] = str(args.game_port)

    asyncio.run(run_servers(args.host, args.ip, args.http_port, args.login_port, args.game_port))


if __name__ == "__main__":
    main()
