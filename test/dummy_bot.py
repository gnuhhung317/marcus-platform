import argparse
import hashlib
import hmac
import json
import time
import uuid
from dataclasses import dataclass
from typing import Dict, Tuple
from urllib import error, request


VALID_ACTIONS = {"OPEN_LONG", "CLOSE_LONG", "OPEN_SHORT", "CLOSE_SHORT", "UPDATE_TP_SL"}
VALID_MARKET_TYPES = {"SPOT", "FUTURE", "MARGIN"}
VALID_ORDER_TYPES = {"LIMIT", "MARKET"}
VALID_MARGIN_MODES = {"CROSS", "ISOLATED"}


@dataclass
class SimulationConfig:
    base_url: str
    path: str
    bot_id: str
    bot_api_key: str
    bot_secret: str
    action: str
    market_type: str
    order_type: str
    symbol: str
    entry: float | None
    stop_loss: float
    take_profit: float
    amount: float | None
    leverage: int | None
    margin_mode: str | None
    reduce_only: bool | None
    timeframe: str | None
    count: int
    interval_ms: int
    timeout_seconds: int
    dry_run: bool


def build_signal(config: SimulationConfig) -> Dict[str, object]:
    signal: Dict[str, object] = {
        "signalId": f"sig-{uuid.uuid4()}",
        "botId": config.bot_id,
        "action": config.action,
        "marketType": config.market_type,
        "orderType": config.order_type,
        "symbol": config.symbol,
        "stopLoss": config.stop_loss,
        "takeProfit": config.take_profit,
        "amount": config.amount,
        "leverage": config.leverage,
        "marginMode": config.margin_mode,
        "reduceOnly": config.reduce_only,
        "status": "VALIDATED",
        "generatedTimestamp": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()),
        "timeframe": config.timeframe,
        "metadata": {"source": "dummy-bot"},
    }

    # entry is required by backend for LIMIT orders, optional for MARKET.
    if config.order_type == "LIMIT":
        signal["entry"] = config.entry
    elif config.entry is not None:
        signal["entry"] = config.entry

    # Keep payload clean and rely on backend defaults for omitted optionals.
    return {k: v for k, v in signal.items() if v is not None}


def sign_request(bot_secret: str, timestamp: str, body: str) -> str:
    signature_payload = f"{timestamp}\n{body}"
    return hmac.new(bot_secret.encode("utf-8"), signature_payload.encode("utf-8"), hashlib.sha256).hexdigest()


def send_signal(config: SimulationConfig, signal: Dict[str, object]) -> Tuple[bool, str]:
    method = "POST"
    body = json.dumps(signal, separators=(",", ":"))
    timestamp = str(int(time.time() * 1000))
    signature = sign_request(config.bot_secret, timestamp, body)

    url = f"{config.base_url.rstrip('/')}{config.path}"
    headers = {
        "X-Bot-Api-Key": config.bot_api_key,
        "X-Timestamp": timestamp,
        "X-Signature": signature,
        "Content-Type": "application/json",
    }

    if config.dry_run:
        print("[DRY-RUN] Would send request")
        print(f"URL: {url}")
        print(f"Headers: {headers}")
        print(f"Body: {body}\n")
        return True, "dry-run"

    req = request.Request(url=url, data=body.encode("utf-8"), headers=headers, method=method)
    try:
        with request.urlopen(req, timeout=config.timeout_seconds) as resp:
            response_text = resp.read().decode("utf-8", errors="replace")
            return 200 <= resp.status < 300, f"HTTP {resp.status}: {response_text}"
    except error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        return False, f"HTTP {exc.code}: {detail}"
    except Exception as exc:  # noqa: BLE001 - simple script-level error capture
        return False, f"ERROR: {exc}"


def parse_args() -> SimulationConfig:
    parser = argparse.ArgumentParser(
        description="Dummy bot script that sends HMAC-signed signals to the ingestion API."
    )
    parser.add_argument("--base-url", default="http://localhost:8080", help="Base API URL")
    parser.add_argument("--path", default="/api/v1/signals", help="Signal ingestion path")
    parser.add_argument("--bot-id", default="bot-marcus-001", help="Bot identifier")
    parser.add_argument("--bot-api-key", required=True, help="Bot API key sent as X-Bot-Api-Key")
    parser.add_argument("--bot-secret", required=True, help="Raw bot secret for HMAC signature")
    parser.add_argument("--action", default="OPEN_LONG", help="Signal action")
    parser.add_argument("--market-type", default="SPOT", help="Market type: SPOT|FUTURE|MARGIN")
    parser.add_argument("--order-type", default="LIMIT", help="Order type: LIMIT|MARKET")
    parser.add_argument("--symbol", default="BTC/USDT", help="Trading symbol")
    parser.add_argument("--entry", type=float, default=52400.5, help="Entry price (required for LIMIT)")
    parser.add_argument("--stop-loss", type=float, default=51000.0, help="Stop loss price")
    parser.add_argument("--take-profit", type=float, default=56000.0, help="Take profit price")
    parser.add_argument("--amount", type=float, default=None, help="Order amount in base asset")
    parser.add_argument("--leverage", type=int, default=None, help="Futures leverage (1-125)")
    parser.add_argument("--margin-mode", default=None, help="Futures margin mode: CROSS|ISOLATED")
    parser.add_argument("--reduce-only", action="store_true", help="Set reduceOnly=true")
    parser.add_argument("--timeframe", default="1h", help="Signal timeframe, e.g. 15m, 1h, 1d")
    parser.add_argument("--count", type=int, default=1, help="Number of signals to send")
    parser.add_argument("--interval-ms", type=int, default=0, help="Delay between requests in milliseconds")
    parser.add_argument("--timeout-seconds", type=int, default=10, help="HTTP timeout in seconds")
    parser.add_argument("--dry-run", action="store_true", help="Print signed requests without sending")

    args = parser.parse_args()

    action = args.action.strip().upper()
    market_type = args.market_type.strip().upper()
    order_type = args.order_type.strip().upper()
    margin_mode = args.margin_mode.strip().upper() if args.margin_mode else None

    if action not in VALID_ACTIONS:
        parser.error(f"--action must be one of: {sorted(VALID_ACTIONS)}")
    if market_type not in VALID_MARKET_TYPES:
        parser.error(f"--market-type must be one of: {sorted(VALID_MARKET_TYPES)}")
    if order_type not in VALID_ORDER_TYPES:
        parser.error(f"--order-type must be one of: {sorted(VALID_ORDER_TYPES)}")
    if margin_mode and margin_mode not in VALID_MARGIN_MODES:
        parser.error(f"--margin-mode must be one of: {sorted(VALID_MARGIN_MODES)}")
    if order_type == "LIMIT" and args.entry is None:
        parser.error("--entry is required when --order-type=LIMIT")
    if args.amount is not None and args.amount <= 0:
        parser.error("--amount must be > 0")
    if args.leverage is not None and not (1 <= args.leverage <= 125):
        parser.error("--leverage must be between 1 and 125")

    reduce_only = True if args.reduce_only else None

    return SimulationConfig(
        base_url=args.base_url,
        path=args.path,
        bot_id=args.bot_id,
        bot_api_key=args.bot_api_key,
        bot_secret=args.bot_secret,
        action=action,
        market_type=market_type,
        order_type=order_type,
        symbol=args.symbol,
        entry=args.entry,
        stop_loss=args.stop_loss,
        take_profit=args.take_profit,
        amount=args.amount,
        leverage=args.leverage,
        margin_mode=margin_mode,
        reduce_only=reduce_only,
        timeframe=args.timeframe,
        count=max(args.count, 1),
        interval_ms=max(args.interval_ms, 0),
        timeout_seconds=max(args.timeout_seconds, 1),
        dry_run=args.dry_run,
    )


def main() -> None:
    config = parse_args()

    success_count = 0
    failure_count = 0
    started_at = time.time()

    for index in range(1, config.count + 1):
        signal = build_signal(config)
        is_success, detail = send_signal(config, signal)

        if is_success:
            success_count += 1
            print(f"[{index}/{config.count}] SUCCESS - signalId={signal['signalId']} - {detail}")
        else:
            failure_count += 1
            print(f"[{index}/{config.count}] FAILURE - signalId={signal['signalId']} - {detail}")

        if index < config.count and config.interval_ms > 0:
            time.sleep(config.interval_ms / 1000)

    duration = time.time() - started_at
    print("\n=== Dummy Bot Summary ===")
    print(f"Total: {config.count}")
    print(f"Success: {success_count}")
    print(f"Failure: {failure_count}")
    print(f"Duration: {duration:.2f}s")


if __name__ == "__main__":
    main()
