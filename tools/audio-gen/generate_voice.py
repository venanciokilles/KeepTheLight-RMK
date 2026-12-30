#!/usr/bin/env python3
"""Vozes em inglês, geradas aqui na máquina.

Dois motores:
  qwen        Qwen3-TTS 1.7B (padrão). Cria a voz a partir de uma descrição (--voice) ou imita um áudio (--ref).
  chatterbox  Chatterbox, da Resemble AI. Tem controle direto de exagero emocional (--exaggeration e --cfg).
"""
import argparse
import json
import os
import sys
import time

import comum

JUNTAS = 4  # quantas falas o qwen gera ao mesmo tempo no --batch; cabe com folga em 8 GB
VOZ_PADRAO = ("A tired, frightened man in his forties, low gravelly voice, close to the microphone, "
              "whispering, with audible breathing. Realistic horror film acting.")


def argumentos():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--text", help="texto em inglês")
    p.add_argument("--ref", help="WAV com a voz a imitar (5 a 15 s, sem ruído)")
    p.add_argument("--ref-text", help="o que é dito no --ref; no qwen melhora bastante a imitação")
    p.add_argument("--voice", help="qwen: descrição em inglês da voz e da atuação (sem --ref)")
    p.add_argument("--exaggeration", type=float, default=0.7, help="0 contido, 0.7 terror dramático, acima de 1 descontrolado")
    p.add_argument("--cfg", type=float, default=0.5, help="chatterbox: menor = fala mais lenta e solta")
    p.add_argument("--engine", choices=["qwen", "chatterbox"], default="qwen")
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--out", help="WAV de saída")
    p.add_argument("--batch", help="JSON com uma lista de {text, out, ref?, ref_text?, voice?, exaggeration?, cfg?, seed?}: carrega o modelo uma vez só e pula o que já existe")
    a = p.parse_args()
    if not a.batch and not (a.text and a.out):
        p.error("passe --text e --out, ou --batch")
    return a


def tom(exagero: float) -> str:
    """O qwen não tem botão de exagero: ele obedece a uma direção de cena."""
    if exagero < 0.35:
        return " Restrained, almost no emotion on the surface."
    if exagero < 0.6:
        return " Natural, understated emotion."
    if exagero < 0.9:
        return " Strong, dramatic emotion, tense."
    return " Extreme emotion, on the edge of losing control."


def com_qwen(torch, falas):
    from qwen_tts import Qwen3TTSModel
    carregado, prontas = {}, {}

    def modelo(qual):
        if qual not in carregado:
            carregado.clear()
            torch.cuda.empty_cache()  # um de cada vez, para caber em 8 GB
            m = Qwen3TTSModel.from_pretrained(f"Qwen/Qwen3-TTS-12Hz-1.7B-{qual}", device_map="cuda:0",
                                              dtype=torch.bfloat16, attn_implementation="sdpa")
            # o decodificador fica no processador: na placa AMD ele passa minutos compilando
            m.model.speech_tokenizer.model.to("cpu", torch.float32)
            m.model.speech_tokenizer.device = torch.device("cpu")
            carregado[qual] = m
        return carregado[qual]

    # falas seguidas do mesmo tipo e com a mesma emoção saem juntas: é bem mais rápido
    grupos = []
    for f in falas:
        chave = (bool(f.get("ref")), f["exaggeration"], f["seed"])
        if grupos and grupos[-1][0] == chave and len(grupos[-1][1]) < JUNTAS:
            grupos[-1][1].append(f)
        else:
            grupos.append((chave, [f]))
    for (imita, exagero, semente), g in grupos:
        textos = [f["text"] for f in g]
        extra = dict(language=["English"] * len(g), temperature=min(max(0.65 + 0.35 * exagero, 0.5), 1.1),
                     max_new_tokens=int(12.5 * (4 + max(map(len, textos)) / 7)))  # 12,5 blocos por segundo: corta quem dispara
        if imita:
            m = modelo("Base")
            for f in g:
                r = (f["ref"], f.get("ref_text"))
                if r not in prontas:
                    prontas[r] = m.create_voice_clone_prompt(ref_audio=r[0], ref_text=r[1], x_vector_only_mode=not r[1])[0]
            torch.manual_seed(semente)
            ondas, taxa = m.generate_voice_clone(text=textos, voice_clone_prompt=[prontas[f["ref"], f.get("ref_text")] for f in g], **extra)
        else:
            m = modelo("VoiceDesign")
            torch.manual_seed(semente)
            ondas, taxa = m.generate_voice_design(text=textos, instruct=[(f.get("voice") or VOZ_PADRAO) + tom(exagero) for f in g], **extra)
        for f, onda in zip(g, ondas):
            yield f, onda, taxa


def com_chatterbox(torch, falas):
    from chatterbox.tts import ChatterboxTTS
    m = ChatterboxTTS.from_pretrained(device="cuda")
    for f in falas:
        torch.manual_seed(f["seed"])
        w = m.generate(f["text"], audio_prompt_path=f.get("ref"), exaggeration=f["exaggeration"], cfg_weight=f["cfg"])
        yield f, w.squeeze(0).cpu().numpy(), m.sr


def main():
    a = argumentos()
    comum.no_ambiente(".venv" if a.engine == "qwen" else ".venv-chatterbox")
    base = {"ref": a.ref, "ref_text": a.ref_text, "voice": a.voice, "exaggeration": a.exaggeration, "cfg": a.cfg, "seed": a.seed}
    falas = [f for x in json.load(open(a.batch)) if not os.path.exists((f := {**base, **x})["out"])] if a.batch else [{**base, "text": a.text, "out": a.out}]
    if not falas:
        sys.exit("nada a fazer: todas as falas do lote já existem")
    if a.engine == "chatterbox" and any(f.get("voice") for f in falas):
        print("aviso: --voice só vale no qwen; aqui a voz vem do --ref", file=sys.stderr)
    torch = comum.placa()
    t = time.time()
    for f, onda, taxa in (com_qwen if a.engine == "qwen" else com_chatterbox)(torch, falas):
        comum.salvar(onda, taxa, f["out"])
        print(f"  {time.time() - t:.1f} s para gerar", flush=True)
        t = time.time()
    comum.memoria(torch)


if __name__ == "__main__":
    main()
