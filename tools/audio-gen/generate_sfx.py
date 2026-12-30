#!/usr/bin/env python3
"""Efeitos e ambiências com o TangoFlux, gerados aqui na máquina.

ATENÇÃO: a licença do modelo é só para pesquisa e uso não comercial. Leia o README antes de pôr o som num jogo.
"""
import argparse
import time

import comum


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--prompt", required=True, help="descrição detalhada em inglês")
    p.add_argument("--duration", type=float, default=5.0, help="segundos, de 1 a 30")
    p.add_argument("--steps", type=int, default=50, help="mais passos = mais limpo e mais lento")
    p.add_argument("--guidance", type=float, default=4.5, help="quanto obedece ao texto")
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--out", required=True, help="WAV de saída")
    a = p.parse_args()
    if not 1.0 <= a.duration <= 30.0:
        p.error("--duration vai de 1 a 30 segundos")
    comum.no_ambiente(".venv")
    torch = comum.placa()
    from tangoflux import TangoFluxInference
    m = TangoFluxInference(name="declare-lab/TangoFlux", device="cpu")
    m.model.to("cuda")
    torch.manual_seed(a.seed)
    t = time.time()
    with torch.no_grad():
        latentes = m.model.inference_flow(a.prompt, duration=a.duration, num_inference_steps=a.steps, guidance_scale=a.guidance)
        # a última etapa vai no processador: na placa ela pede mais que os 8 GB
        onda = m.vae.decode(latentes.transpose(2, 1).to("cpu", torch.float32)).sample[0][:, :int(a.duration * m.vae.config.sampling_rate)]
    print(f"  {time.time() - t:.1f} s para gerar")
    comum.salvar(onda.float().numpy(), m.vae.config.sampling_rate, a.out)
    comum.memoria(torch)


if __name__ == "__main__":
    main()
