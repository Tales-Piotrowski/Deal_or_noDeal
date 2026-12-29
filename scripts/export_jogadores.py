import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))

from jogadores import (
    NOMES_POSICOES,
    ORDEM_POSICOES_5,
    ORDEM_POSICOES_11,
    jogadores_externos,
    jogadores_por_posicao,
)

data = {
    "ordens": {
        "5": ORDEM_POSICOES_5,
        "11": ORDEM_POSICOES_11,
    },
    "nomes_posicoes": NOMES_POSICOES,
    "jogadores": jogadores_por_posicao,
    "externos": jogadores_externos,
}

(root / "static" / "jogadores.json").write_text(
    json.dumps(data, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8",
)
