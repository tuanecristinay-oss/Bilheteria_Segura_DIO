"""Bilheteria Segura. Uma sessão de cinema inteiramente fictícia."""
from __future__ import annotations

import json
import platform
import tempfile
from email.message import EmailMessage
from pathlib import Path

import cryptography
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from sala import exibir_sala

LUGARES = tuple(f"{fila}{n:02}" for fila in "ABC" for n in range(1, 5))
INICIO = frozenset(("A01", "A02", "B02", "C04"))
# Três atendimentos já escritos. O programa não solicita nem escuta digitação.
CENAS = (
    ("18h07", ("B", "0", "4", "CORRIGIR", "3", "CONFIRMAR")),
    ("18h08", ("C", "0", "1", "CANCELAR")),
    ("18h09", ("A", "0", "2", "CONFIRMAR")),
)
CAMPOS = ("vendas", "cancelamentos", "conflitos", "correcoes")
AVISO = (
    "CENA FICTÍCIA DE RESGATE | Sala Aurora\n"
    "Neste exercício, uma mensagem alega que o mapa ficou indisponível e pede resgate.\n"
    "Não existe pagamento. Os arquivos de exemplo continuam legíveis.\n"
    "Suspenda as vendas no cenário até conferir as reservas mais recentes.\n"
)


def processar_turno():
    """Emula somente as três operações do roteiro acima."""
    vendidos = set(INICIO)
    totais = dict.fromkeys(CAMPOS, 0)
    historico = []
    for hora, etapas in CENAS:
        escolha = []
        historico.append(f"{hora}  {' '.join(etapas)}")
        for acao in etapas:
            if acao == "CORRIGIR":
                escolha.pop()
                totais["correcoes"] += 1
            elif acao == "CANCELAR":
                totais["cancelamentos"] += 1
                break
            elif acao == "CONFIRMAR":
                lugar = "".join(escolha)
                if lugar not in LUGARES:
                    raise ValueError("Assento inexistente no roteiro.")
                if lugar in vendidos:
                    totais["conflitos"] += 1
                else:
                    vendidos.add(lugar)
                    totais["vendas"] += 1
                break
            else:
                escolha.append(acao)
    return frozenset(vendidos), totais, historico


def mapa_csv(vendidos) -> bytes:
    linhas = ["poltrona,situacao"]
    for lugar in LUGARES:
        estado = "vendida" if lugar in vendidos else "livre"
        linhas.append(f"{lugar},{estado}")
    return ("\n".join(linhas) + "\n").encode("utf-8")


def restaurar_versoes():
    """Duas fotos da sala, com chave nova por execução e nonces distintos."""
    depois, _, _ = processar_turno()
    aes = AESGCM(AESGCM.generate_key(bit_length=128))
    recuperadas = {}
    testes = []
    for numero, (instante, lugares) in enumerate((("18h00", INICIO), ("18h10", depois)), 1):
        contexto = f"sala-aurora/{instante}".encode()
        nonce = numero.to_bytes(12, "big")
        original = mapa_csv(lugares)
        pacote = aes.encrypt(nonce, original, contexto)
        legivel = aes.decrypt(nonce, pacote, contexto)
        if legivel != original:
            raise RuntimeError("O mapa recuperado difere do original.")
        try:
            aes.decrypt(nonce, pacote, b"outra-sala")
        except InvalidTag:
            bloqueou = True
        else:
            raise RuntimeError("Não foi possível garantir o vínculo com a sessão.")
        recuperadas[instante] = legivel
        testes.append({
            "horario": instante, "bytes_csv": len(original), "bytes_cifrados": len(pacote),
            "recuperacao_identica": legivel == original, "contexto_errado_recusado": bloqueou,
        })
    return recuperadas, testes


def ocupacao(conteudo: bytes) -> set[str]:
    linhas = conteudo.decode().splitlines()[1:]
    return {linha.split(",")[0] for linha in linhas if linha.endswith(",vendida")}


def preparar_boletim(totais: dict) -> bytes:
    """Uma caixa de saída fictícia aceita exclusivamente quatro contagens."""
    if set(totais) != set(CAMPOS) or any(
        type(valor) is not int or not 0 <= valor <= len(CENAS) for valor in totais.values()
    ):
        raise ValueError("A mensagem só admite as quatro contagens previstas no turno.")
    carta = EmailMessage()
    carta["From"] = "sala@cinema.invalid"
    carta["To"] = "equipe@cinema.invalid"
    carta["Subject"] = "Boletim local do exercício de bilheteria"
    carta.set_content(
        "Resumo fictício do turno\n"
        f"Vendas: {totais['vendas']}\nCancelamentos: {totais['cancelamentos']}\n"
        f"Conflitos: {totais['conflitos']}\nCorreções: {totais['correcoes']}\n"
    )
    return carta.as_bytes()


def executar() -> Path:
    pasta = Path(tempfile.mkdtemp(prefix="sessao_", dir="."))
    atuais, totais, historico = processar_turno()
    (pasta / "mapa_original.csv").write_bytes(mapa_csv(atuais))
    (pasta / "aviso_exercicio.txt").write_bytes(AVISO.encode())
    mapas, controles = restaurar_versoes()
    for horario, conteudo in mapas.items():
        (pasta / f"restaurado_{horario}.csv").write_bytes(conteudo)
    antes, depois = ocupacao(mapas["18h00"]), ocupacao(mapas["18h10"])
    divergencia = sorted(antes ^ depois)
    (pasta / "roteiro_ficticio.txt").write_text(
        "SIMULAÇÃO | eventos definidos no programa\n" + "\n".join(historico) + "\n",
        encoding="utf-8",
    )
    (pasta / "indicadores.txt").write_text(
        "\n".join(f"{campo}={totais[campo]}" for campo in CAMPOS) + "\n", encoding="utf-8"
    )
    try:
        preparar_boletim({**totais, "detalhes": "campo de teste"})
    except ValueError:
        bloqueado = True
    else:
        raise RuntimeError("O boletim permitiu um campo não autorizado.")
    (pasta / "boletim_local.eml").write_bytes(preparar_boletim(totais))
    dados = {
        "python": platform.python_version(), "cryptography": cryptography.__version__,
        "capacidade": len(LUGARES), "contagens": totais,
        "vendidas_18h00": sorted(antes), "vendidas_18h10": sorted(depois),
        "alteracoes": divergencia, "controle_aes_gcm": controles,
        "passos_ficticios": sum(len(seq) for _, seq in CENAS),
        "caracteres_ficticios": sum(len(e) == 1 for _, seq in CENAS for e in seq),
        "campo_extra_bloqueado": bloqueado,
    }
    (pasta / "turno.json").write_text(
        json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (pasta / "sala.html").write_text(exibir_sala(dados, LUGARES), encoding="utf-8")
    print(f"Sala Aurora | De {len(antes)} para {len(depois)} poltronas vendidas.")
    print(f"Conferir antes de reabrir: {', '.join(divergencia)}.")
    print("Duas versões recuperadas. Contexto trocado e campo extra recusados.")
    print(f"Abra {pasta.name}/sala.html")
    return pasta


if __name__ == "__main__":
    executar()
