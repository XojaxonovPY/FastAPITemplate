import argparse
import secrets
from pathlib import Path

SECRET_KEYS = ("SECRET_KEY", "SESSION_SECRET_KEY", "ADMIN_SECRET_KEY")


def generate_secrets(length: int = 32) -> dict[str, str]:
    """Kriptografik jihatdan xavfsiz secret keylarni generatsiya qiladi."""
    return {
        "SECRET_KEY": secrets.token_hex(length),
        "SESSION_SECRET_KEY": secrets.token_urlsafe(length),
        "ADMIN_SECRET_KEY": secrets.token_urlsafe(length),
    }


def write_to_env(env_path: Path, generated: dict[str, str]) -> None:
    """Mavjud .env faylini buzmasdan secret keylarni yangilaydi yoki qo'shadi."""
    lines = env_path.read_text(encoding="utf-8").splitlines() if env_path.exists() else []
    updated_lines: list[str] = []
    seen_keys: set[str] = set()

    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            updated_lines.append(line)
            continue

        key = stripped.split("=", 1)[0].strip()
        if key in generated:
            updated_lines.append(f"{key}={generated[key]}")
            seen_keys.add(key)
        else:
            updated_lines.append(line)

    for key, value in generated.items():
        if key not in seen_keys:
            updated_lines.append(f"{key}={value}")

    env_path.write_text("\n".join(updated_lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Loyiha uchun xavfsiz secret keylar generatori")
    parser.add_argument(
        "--write",
        action="store_true",
        help="Generatsiya qilingan kalitlarni to'g'ridan-to'g'ri .env fayliga yozish",
    )
    parser.add_argument(
        "--env-file",
        type=Path,
        default=Path(__file__).resolve().parent / ".env",
        help="Yoziladigan .env fayl manzili (standart: .env)",
    )
    args = parser.parse_args()

    generated = generate_secrets()
    for key, value in generated.items():
        print(f"{key}={value}")

    if args.write:
        write_to_env(args.env_file, generated)
        print(f"\nKalitlar {args.env_file} fayliga yozildi.")


if __name__ == "__main__":
    main()
