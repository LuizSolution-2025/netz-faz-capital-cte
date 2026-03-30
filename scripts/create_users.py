#!/usr/bin/env python3
"""
Gera o arquivo auth/users.yaml com credenciais de acesso.

Execute uma vez em cada novo ambiente:
    python scripts/create_users.py
"""

import os
import yaml
import bcrypt


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def main():
    os.makedirs("auth", exist_ok=True)

    config = {
        "credentials": {
            "usernames": {
                "admin": {
                    "email": "admin@netz.com.br",
                    "name": "Administrador NETZ",
                    "password": hash_password("admin123"),
                    "role": "admin",
                },
                "fazcapital": {
                    "email": "gestao@fazcapital.com.br",
                    "name": "Faz Capital Gestão",
                    "password": hash_password("fazcapital123"),
                    "role": "viewer",
                },
            }
        },
        "cookie": {
            "expiry_days": 0.042,  # ~1 hora (sobrescrito em app.py)
            "key": "netz_faz_capital_dashboard_2026",
            "name": "netz_cte_auth_v2",
        },
    }

    output_path = "auth/users.yaml"
    with open(output_path, "w") as f:
        yaml.dump(config, f, default_flow_style=False, allow_unicode=True)

    print(f"OK Arquivo {output_path} criado com sucesso!")
    print()
    print("Usuarios criados:")
    print("  admin      / admin123      -> perfil: admin")
    print("  fazcapital / fazcapital123 -> perfil: viewer")
    print()
    print("IMPORTANTE: Altere as senhas antes de usar em producao!")
    print("   Edite este script e execute novamente para gerar novos hashes.")


if __name__ == "__main__":
    main()
