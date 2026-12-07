"""Publica este repositorio como un Space de Hugging Face (Docker).

Lo ejecuta el workflow .github/workflows/huggingface.yml en cada push a main.
Necesita el secreto HF_TOKEN (token de escritura de Hugging Face) en el repo de GitHub;
sin él, termina sin hacer nada. El token nunca se guarda en el repositorio.
"""
from __future__ import annotations

import os
import shutil
import tempfile
from pathlib import Path

from huggingface_hub import HfApi

IGNORAR = shutil.ignore_patterns(
    ".git", ".github", "tests", "railway.json", "requirements-dev.txt",
    "__pycache__", "*.pyc", ".pytest_cache", ".venv",
)


def main() -> None:
    token = os.environ.get("HF_TOKEN")
    if not token:
        print("No hay secreto HF_TOKEN: no se publica en Hugging Face.")
        return

    api = HfApi(token=token)
    usuario = api.whoami()["name"]
    repo_id = f"{usuario}/{os.environ['SPACE_NAME']}"
    api.create_repo(repo_id, repo_type="space", space_sdk="docker", exist_ok=True)

    raiz = Path(__file__).resolve().parents[2]
    destino = Path(tempfile.mkdtemp()) / "space"
    shutil.copytree(raiz, destino, ignore=IGNORAR)

    # Hugging Face lee la configuración del Space desde la cabecera del README.
    cabecera = "\n".join([
        "---",
        f"title: {os.environ['SPACE_TITLE']}",
        f"emoji: {os.environ.get('SPACE_EMOJI', '📊')}",
        "colorFrom: yellow",
        "colorTo: gray",
        "sdk: docker",
        "app_port: 7860",
        "pinned: false",
        "license: mit",
        f"short_description: {os.environ['SPACE_DESC'][:60]}",
        "---",
        "",
        "",
    ])
    readme = destino / "README.md"
    readme.write_text(cabecera + readme.read_text(encoding="utf-8"), encoding="utf-8")

    api.upload_folder(
        folder_path=str(destino),
        repo_id=repo_id,
        repo_type="space",
        commit_message=f"Sincronizado desde GitHub ({os.environ.get('GITHUB_SHA', 'local')[:7]})",
        delete_patterns="*",
    )
    sub = repo_id.lower().replace("/", "-").replace("_", "-").replace(".", "-")
    print(f"Space: https://huggingface.co/spaces/{repo_id}")
    print(f"App:   https://{sub}.hf.space")


if __name__ == "__main__":
    main()
