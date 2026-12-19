"""Cenários de aceitação da bilheteria fictícia."""
import io
import json
import os
import unittest
from contextlib import redirect_stdout
from email import policy
from email.parser import BytesParser
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import bilheteria as sala


class TurnoDaSala(unittest.TestCase):
    def test_correcao_cancelamento_e_conflito(self):
        lugares, totais, _ = sala.processar_turno()
        self.assertEqual(lugares, {"A01", "A02", "B02", "B03", "C04"})
        self.assertNotIn("C01", lugares)
        self.assertNotIn("B04", lugares)
        self.assertEqual(totais, dict(vendas=1, cancelamentos=1, conflitos=1, correcoes=1))

    def test_restauro_das_duas_versoes(self):
        mapas, _ = sala.restaurar_versoes()
        self.assertEqual(len(mapas["18h10"].splitlines()), 13)
        self.assertEqual(mapas["18h00"], sala.mapa_csv(sala.INICIO))
        self.assertEqual(mapas["18h10"], sala.mapa_csv(sala.processar_turno()[0]))
        self.assertEqual(sala.ocupacao(mapas["18h10"]) ^ sala.ocupacao(mapas["18h00"]), {"B03"})

    def test_identificacao_incorreta_da_sala_e_recusada(self):
        _, ensaios = sala.restaurar_versoes()
        self.assertEqual(len(ensaios), 2)
        self.assertTrue(all(item["contexto_errado_recusado"] for item in ensaios))

    def test_boletim_bloqueia_dados_fora_da_lista_permitida(self):
        padrao = sala.processar_turno()[1]
        for dados in (
            {**padrao, "poltrona": "B03"}, {**padrao, "conflitos": "texto"},
            {**padrao, "correcoes": -1}, {**padrao, "vendas": True}, {"vendas": 1},
        ):
            with self.subTest(dados=dados), self.assertRaises(ValueError):
                sala.preparar_boletim(dados)

    def test_mensagem_local_nao_revela_escolhas(self):
        dados = sala.preparar_boletim(sala.processar_turno()[1])
        msg = BytesParser(policy=policy.default).parsebytes(dados)
        self.assertIn("Vendas: 1", msg.get_content())
        self.assertEqual(str(msg["To"]), "equipe@cinema.invalid")
        self.assertFalse(msg.is_multipart())
        for valor in ("18h07", "CANCELAR", "CORRIGIR", *sala.LUGARES):
            self.assertNotIn(valor, msg.get_content())

    def test_arquivos_independentes_sem_conexao(self):
        anterior = Path.cwd()
        with TemporaryDirectory() as temp:
            try:
                os.chdir(temp)
                Path("mapa_original.csv").write_bytes(b"intacto")
                with patch("socket.socket", side_effect=AssertionError("Rede inesperada")):
                    with redirect_stdout(io.StringIO()):
                        pasta = sala.executar()
                        outra = sala.executar()
                self.assertNotEqual(pasta, outra)
                self.assertEqual(Path("mapa_original.csv").read_bytes(), b"intacto")
                self.assertEqual((pasta / "mapa_original.csv").read_bytes(),
                                 (pasta / "restaurado_18h10.csv").read_bytes())
                dados = json.loads((pasta / "turno.json").read_text(encoding="utf-8"))
                self.assertEqual((dados["passos_ficticios"], dados["caracteres_ficticios"]), (14, 10))
                self.assertEqual(dados["alteracoes"], ["B03"])
                self.assertTrue(dados["campo_extra_bloqueado"])
                self.assertEqual(len((pasta / "indicadores.txt").read_text().splitlines()), 4)
            finally:
                os.chdir(anterior)


if __name__ == "__main__":
    unittest.main(verbosity=2)
