"""Testes do script medir_texto.py. Rode com: python3 -m unittest discover -s tests"""
import io
import json
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "linguagem-simples" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import medir_texto as mt  # noqa: E402

BUROCRATICO = (
    "Vimos por meio desta cientificar Vossa Senhoria de que, em consonância com o "
    "disposto no art. 34 da Lei Municipal nº 2.150/2019, foi constatada pela Divisão "
    "de Dívida Ativa a existência de débitos relativos ao IPTU do exercício de 2025, "
    "no montante de R$ 1.847,36, já acrescido de multa de 2% e juros de 1% ao mês.\n\n"
    "Outrossim, o adimplemento deverá ser efetuado até o dia 30/11/2026, das 8h às "
    "16h30, mediante a emissão de DAM em www.exemplo.gov.br/financas.\n"
)
SIMPLES = (
    "Você tem uma dívida de R$ 1.847,36 do Imposto Predial e Territorial Urbano "
    "(IPTU) de 2025. O valor já inclui multa de 2% e juros de 1% ao mês.\n\n"
    "Pague até 30 de novembro de 2026. O atendimento é das 8h às 16h30.\n\n"
    "- Emita a guia em www.exemplo.gov.br/financas.\n"
    "- A regra está no artigo 34 da Lei Municipal nº 2.150/2019.\n"
)


class Frases(unittest.TestCase):
    def test_abreviaturas_nao_cortam_a_frase(self):
        frases = mt.separar_frases(
            "O Sr. João leu o art. 5º da lei. A Dra. Ana assinou na p. 12. Fim."
        )
        self.assertEqual(len(frases), 3)

    def test_numeros_com_ponto_nao_cortam(self):
        frases = mt.separar_frases("O valor é R$ 1.234,56. Pague até 10.12.2026. Obrigado!")
        self.assertEqual(len(frases), 3)

    def test_iniciais_de_nome(self):
        self.assertEqual(len(mt.separar_frases("Assina Marta R. Figueiredo. Ela é diretora.")), 2)

    def test_titulos_e_assinatura_ficam_fora_das_frases(self):
        texto = "PREFEITURA DE TESTE\nSecretaria de Finanças\n\nPague a guia até sexta-feira.\n\nAtenciosamente,\n\nMaria Souza\n"
        resultado = mt.analisar(texto, [])
        self.assertEqual(resultado["contagens"]["frases"], 1)

    def test_numeracao_de_clausula_nao_e_frase(self):
        texto = (
            "12.1. O cliente fica no plano por 12 meses.\n\n"
            "12.2. Se sair antes, paga multa. A multa é proporcional.\n"
        )
        resultado = mt.analisar(texto, [])
        self.assertEqual(resultado["contagens"]["frases"], 3)
        self.assertEqual(resultado["contagens"]["itens_de_lista"], 2)
        self.assertEqual(len(mt.separar_frases("Veja o item 12.1. Depois, o 12.2. Fim.")), 3)

    def test_lista_markdown_vira_itens(self):
        resultado = mt.analisar("# Título\n\n- Leve o documento.\n- Leve a foto.\n\n1. Entre na fila.\n", [])
        self.assertEqual(resultado["contagens"]["itens_de_lista"], 3)
        self.assertEqual(resultado["contagens"]["frases"], 3)


class Silabas(unittest.TestCase):
    def test_palavras_conhecidas(self):
        casos = {
            "casa": 2, "pagamento": 4, "país": 2, "saúde": 3, "ação": 2,
            "informações": 4, "que": 1, "água": 2, "muito": 2, "prefeitura": 4,
            "dia": 2, "ideia": 3, "praia": 2,
        }
        for palavra, esperado in casos.items():
            self.assertEqual(mt.contar_silabas(palavra), esperado, palavra)


class Diagnostico(unittest.TestCase):
    def test_texto_burocratico_e_dificil_e_o_simples_e_facil(self):
        dificil = mt.analisar(BUROCRATICO)
        facil = mt.analisar(SIMPLES)
        self.assertLess(dificil["legibilidade"]["indice_flesch"], 40)
        self.assertGreater(facil["legibilidade"]["indice_flesch"], 50)
        self.assertGreater(dificil["frases"]["media_de_palavras"], 30)
        self.assertLessEqual(facil["frases"]["media_de_palavras"], 20)

    def test_acha_jargoes_e_nao_conta_duas_vezes(self):
        resultado = mt.analisar(BUROCRATICO)
        termos = {t["termo"] for t in resultado["termos_dificeis"]["termos"]}
        for esperado in ("vimos por meio desta", "outrossim", "adimplir", "Vossa Senhoria"):
            self.assertIn(esperado, termos)
        self.assertEqual(mt.analisar(SIMPLES)["termos_dificeis"]["total"], 0)

    def test_frase_de_enchimento_vence_o_termo_menor(self):
        resultado = mt.analisar("Cumpre salientar que o prazo acabou.")
        termos = [t["termo"] for t in resultado["termos_dificeis"]["termos"]]
        self.assertEqual(termos, ["cumpre salientar"])

    def test_voz_passiva(self):
        resultado = mt.analisar("O pedido foi analisado pela equipe. O prazo é válido. A taxa será paga hoje.")
        self.assertEqual(resultado["voz_passiva"]["total"], 2)

    def test_substantivo_no_lugar_de_verbo(self):
        resultado = mt.analisar("O servidor deve proceder à abertura do processo e efetuar o pagamento.")
        self.assertEqual(resultado["substantivo_no_lugar_de_verbo"]["total"], 2)

    def test_siglas(self):
        siglas = {s["sigla"]: s for s in mt.analisar(BUROCRATICO)["siglas"]}
        self.assertEqual(siglas["DAM"]["situacao"], "sem nome completo")
        self.assertTrue(siglas["IPTU"]["muito_conhecida"])
        simples = {s["sigla"]: s for s in mt.analisar(SIMPLES)["siglas"]}
        self.assertEqual(simples["IPTU"]["situacao"], "ok")

    def test_sigla_explicada_so_depois(self):
        siglas = mt.analisar("Emita o DAM hoje. O Documento de Arrecadação Municipal (DAM) vence amanhã.")["siglas"]
        self.assertIn("depois", siglas[0]["situacao"])

    def test_estados_e_numeros_romanos_nao_sao_siglas(self):
        siglas = mt.analisar("Em Campinas, SP, vale o inciso IV do artigo II. Custa R$ 10,00.")["siglas"]
        self.assertEqual(siglas, [])

    def test_texto_vazio_nao_quebra(self):
        resultado = mt.analisar("")
        self.assertEqual(resultado["contagens"]["palavras"], 0)
        self.assertEqual(resultado["legibilidade"]["faixa"], "sem texto")


class Preservacao(unittest.TestCase):
    def test_reescrita_fiel_preserva_tudo(self):
        resultado = mt.conferir_preservacao(BUROCRATICO, SIMPLES)
        self.assertTrue(resultado["tudo_preservado"], resultado)
        self.assertEqual(resultado["itens_que_so_existem_na_versao_nova"], [])

    def test_data_em_formatos_diferentes_e_a_mesma_data(self):
        r = mt.conferir_preservacao("Pague até 05/01/2027.", "Pague até 5 de janeiro de 2027.")
        self.assertTrue(r["tudo_preservado"])
        r = mt.conferir_preservacao("Pague até 05.01.27.", "Pague até 5/1/2027.")
        self.assertTrue(r["tudo_preservado"])

    def test_mes_e_ano_em_formatos_diferentes(self):
        r = mt.conferir_preservacao("Fatura de Setembro/2026.", "Conta de setembro de 2026.")
        self.assertTrue(r["tudo_preservado"], r)
        self.assertEqual(r["itens_que_so_existem_na_versao_nova"], [])
        r = mt.conferir_preservacao(
            "Faturas de setembro e outubro de 2026.",
            "Contas de setembro de 2026 e de outubro de 2026.",
        )
        self.assertTrue(r["tudo_preservado"], r)
        self.assertEqual(r["itens_que_so_existem_na_versao_nova"], [])
        r = mt.conferir_preservacao("Fatura de setembro de 2026.", "Conta de outubro de 2026.")
        self.assertFalse(r["tudo_preservado"])

    def test_data_trocada_e_apontada(self):
        r = mt.conferir_preservacao("Pague até 30/11/2026.", "Pague até 30 de dezembro de 2026.")
        self.assertFalse(r["tudo_preservado"])
        self.assertEqual(r["itens_do_original_ausentes_na_versao_nova"][0]["tipo"], "data")
        self.assertEqual(r["itens_que_so_existem_na_versao_nova"][0]["tipo"], "data")

    def test_valor_trocado_e_apontado(self):
        r = mt.conferir_preservacao("A taxa é de R$ 1.847,36.", "A taxa é de R$ 1.874,36.")
        self.assertEqual(r["itens_do_original_ausentes_na_versao_nova"][0]["no_original"], "R$ 1.847,36")

    def test_valor_em_formatos_diferentes(self):
        r = mt.conferir_preservacao("Custa R$ 80,00 por mês.", "Custa 80 reais por mês.")
        self.assertTrue(r["tudo_preservado"])

    def test_horario_em_formatos_diferentes(self):
        r = mt.conferir_preservacao("Atendimento das 8h às 16h30.", "Atendimento das 8:00 às 16:30.")
        self.assertTrue(r["tudo_preservado"])
        r = mt.conferir_preservacao("A sessão começa às 14 horas.", "A sessão começa às 14h.")
        self.assertTrue(r["tudo_preservado"])

    def test_numero_por_extenso_e_em_digitos(self):
        r = mt.conferir_preservacao("O prazo é de trinta dias.", "O prazo é de 30 dias.")
        self.assertEqual(r["itens_que_so_existem_na_versao_nova"], [])
        r = mt.conferir_preservacao("O prazo é de 15 dias.", "O prazo é de quinze dias.")
        self.assertTrue(r["tudo_preservado"])

    def test_numero_inventado_aparece_como_novo(self):
        r = mt.conferir_preservacao("Procure a secretaria.", "Procure a secretaria em até 10 dias.")
        self.assertEqual(r["itens_que_so_existem_na_versao_nova"][0]["na_versao_nova"], "10")

    def test_numeracao_de_lista_nao_conta_como_numero_novo(self):
        r = mt.conferir_preservacao("Leve o RG e a foto.", "1. Leve o RG.\n2. Leve a foto.\n")
        self.assertEqual(r["itens_que_so_existem_na_versao_nova"], [])

    def test_email_link_e_telefone(self):
        original = "Dúvidas: (19) 3555-0142, ana@exemplo.gov.br ou https://exemplo.gov.br/ajuda."
        r = mt.conferir_preservacao(original, "Ligue para (19) 3555-0142.")
        tipos = sorted(i["tipo"] for i in r["itens_do_original_ausentes_na_versao_nova"])
        self.assertEqual(tipos, ["e-mail", "link"])

    def test_sinais_de_obrigacao(self):
        r = mt.conferir_preservacao("O munícipe deverá comparecer.", "Você pode ir, se quiser.")
        sinais = r["sinais_de_obrigacao_e_permissao"]
        self.assertEqual(sinais["dever (deve, deverá, devem)"], {"original": 1, "versao_nova": 0})
        self.assertGreater(sinais["permissão (pode, poderá, facultado, opcional)"]["versao_nova"], 0)


class Arquivos(unittest.TestCase):
    def test_le_docx(self):
        xml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            "<w:body><w:p><w:r><w:t>Primeiro parágrafo.</w:t></w:r></w:p>"
            "<w:p><w:r><w:t>Segundo </w:t></w:r><w:r><w:t>parágrafo.</w:t></w:r></w:p>"
            "</w:body></w:document>"
        )
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "teste.docx"
            with zipfile.ZipFile(caminho, "w") as pacote:
                pacote.writestr("word/document.xml", xml)
            self.assertEqual(mt.ler_texto(str(caminho)), "Primeiro parágrafo.\n\nSegundo parágrafo.")

    def test_linha_de_comando_em_json(self):
        with tempfile.TemporaryDirectory() as pasta:
            original = Path(pasta) / "original.txt"
            novo = Path(pasta) / "novo.md"
            original.write_text(BUROCRATICO, encoding="utf-8")
            novo.write_text(SIMPLES, encoding="utf-8")
            saida = io.StringIO()
            with redirect_stdout(saida):
                codigo = mt.main(["comparar", str(original), str(novo), "--formato", "json"])
            self.assertEqual(codigo, 0)
            resultado = json.loads(saida.getvalue())
            self.assertTrue(resultado["preservacao"]["tudo_preservado"])
            saida = io.StringIO()
            with redirect_stdout(saida):
                mt.main(["analisar", str(original)])
            self.assertIn("DIAGNÓSTICO DO TEXTO", saida.getvalue())

    def test_arquivo_em_cp1252(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "antigo.txt"
            caminho.write_bytes("Informação útil.".encode("cp1252"))
            self.assertEqual(mt.ler_texto(str(caminho)), "Informação útil.")


if __name__ == "__main__":
    unittest.main()
