"""O que os dois geradores dividem: placa certa, ambiente certo, WAV pronto para o jogo."""
import os
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TAXA = 44100

# Precisa valer antes de o torch carregar. O segundo esconde a placa integrada do Ryzen.
os.environ.setdefault("HSA_OVERRIDE_GFX_VERSION", "11.0.0")
os.environ.setdefault("ROCR_VISIBLE_DEVICES", "0")
os.environ.setdefault("MIOPEN_LOG_LEVEL", "3")
os.environ.setdefault("HF_HOME", str(AQUI / ".modelos"))  # os pesos ficam aqui, fora do git
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")


def no_ambiente(nome: str) -> None:
    """Troca para o Python do ambiente pedido, se ainda não estiver nele."""
    py = AQUI / nome / "bin" / "python"
    if not py.exists():
        sys.exit(f"Falta o ambiente {nome}. Rode ./setup.sh primeiro.")
    if Path(sys.prefix).resolve() != (AQUI / nome).resolve():
        os.execv(str(py), [str(py), *sys.argv])


def placa(minimo_gb: float = 6.0):
    """Confere que o ROCm está na RX 7600, e não na integrada nem no processador."""
    import torch
    if not torch.cuda.is_available():
        sys.exit("O ROCm não achou a placa: torch.cuda.is_available() deu False.")
    p = torch.cuda.get_device_properties(0)
    x = torch.ones(64, 64, device="cuda:0")
    assert float((x @ x)[0, 0]) == 64.0  # enxergar não basta: a conta tem de rodar
    livre, total = (v / 2**30 for v in torch.cuda.mem_get_info(0))
    if total < minimo_gb:
        sys.exit(f"A placa 0 só tem {total:.1f} GB: esta não é a RX 7600.")
    print(f"placa: {p.name} ({getattr(p, 'gcnArchName', '?')}), {total:.1f} GB ({livre:.1f} livres), torch {torch.__version__}")
    return torch


def salvar(onda, taxa: int, saida: str, pico_db: float = -1.0) -> None:
    """WAV PCM de 16 bits, 44100 Hz, com o pico em -1 dB: nunca estoura."""
    import numpy as np
    import soundfile as sf
    import soxr
    o = np.asarray(onda, dtype=np.float32)
    if o.ndim == 2 and o.shape[0] < o.shape[1]:
        o = o.T  # (amostras, canais)
    if taxa != TAXA:
        o = soxr.resample(o, taxa, TAXA, quality="VHQ")
    o = o - o.mean(axis=0)
    pico = float(np.abs(o).max())
    if pico < 1e-5:
        sys.exit("O modelo devolveu silêncio. Tente outra --seed.")
    o = o * (10 ** (pico_db / 20) / pico)
    destino = Path(saida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    sf.write(destino, o, TAXA, subtype="PCM_16")
    print(f"salvo: {destino}  {len(o) / TAXA:.1f} s, 16 bits, {TAXA} Hz")


def memoria(torch) -> None:
    print(f"pico de memória na placa: {torch.cuda.max_memory_allocated() / 2**30:.1f} GB")
