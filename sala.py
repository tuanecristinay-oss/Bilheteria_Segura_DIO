"""Comparador de dois instantes da sessão. Funciona sem servidor e sem JavaScript."""
from html import escape


CSS = """
*{box-sizing:border-box}
body{margin:0;font:16px/1.45 'Inter','Segoe UI',sans-serif;color:#392538;background:#f9f3e8}
h1,h2,p{margin:0}h1{font-size:40px;line-height:1.07;margin:6px 0 9px;letter-spacing:-1.4px}
h1,h2{font-family:'Lora',Georgia,serif}
h2{font-size:21px;line-height:1.2;margin:4px 0 12px}
main{max-width:1100px;padding:26px 30px 16px;margin:auto}
header{display:flex;justify-content:space-between;align-items:center;gap:14px}
.etiqueta{font-size:12px;font-weight:750;letter-spacing:2px;text-transform:uppercase;color:#954328}
.opcoes{display:flex;padding:5px;border:1px solid #cbb4a8;border-radius:40px;gap:5px;background:#fffcf6}
label{cursor:pointer;border-radius:32px;padding:10px 17px;font-weight:650;font-size:15px}
input{position:absolute;opacity:0;width:1px;height:1px}
#antes:checked~header label[for=antes],#agora:checked~header label[for=agora]{background:#522d4c;color:white}
#antes:focus-visible~header label[for=antes],#agora:focus-visible~header label[for=agora]{outline:3px solid #087661}
#antes:checked~.grade .atual,#agora:checked~.grade .antigo{display:none}
.grade{display:grid;grid-template-columns:1.13fr 1fr;gap:20px;margin-top:21px}
.mapa{background:#44273f;color:#fff5df;border-radius:21px;padding:23px 32px}
.tela{border-top:4px solid #ffe2a4;border-radius:50%;margin:18px auto 14px;max-width:365px;text-align:center;padding-top:8px;letter-spacing:4px;font-size:11px}
.lugares{display:grid;grid-template-columns:repeat(4,1fr);gap:13px 14px;max-width:365px;margin:0 auto;}
.assento{font-size:15px;font-weight:700;color:#462c40;text-align:center;padding:12px 0;border-radius:12px 12px 4px 4px;border-bottom:5px solid #78aea5;background:#a4e1d0}
.vendida{background:#f7ac87;border-color:#bd674c}
.mudou{outline:2px dashed #fff1cc;outline-offset:3px}
.legenda{display:flex;justify-content:center;gap:16px;flex-wrap:wrap;margin:23px auto 0;font-size:14px}
i{display:inline-block;width:11px;height:11px;border-radius:3px;background:#a4e1d0;margin-right:6px}
i.ocupada{background:#f7ac87}i.borda{border:1px dashed #fff1cc;background:transparent}
.resumo{background:#fffdf9;border:1px solid #dfcfc3;border-radius:21px;padding:24px}
.resumo p{font-size:15px}
.resumo .etiqueta{font-size:11px;margin-bottom:8px}
hr{border:none;border-top:1px dashed #cead9e;margin:18px 0}
.totais{display:grid;grid-template-columns:1fr 1fr;gap:6px 12px;margin:12px 0 10px}
.totais div{display:flex;justify-content:space-between;padding:6px 9px;font-size:14px;border-radius:6px;background:#f4eae3}
details{font-size:14px;margin-top:13px}summary{cursor:pointer;color:#7f371c;font-weight:700}
details p{margin-top:7px}
footer{display:flex;flex-wrap:wrap;gap:6px 20px;justify-content:space-between;font-size:13px;color:#755761;padding-top:16px}
@media(max-width:780px){.grade{grid-template-columns:1fr}header{align-items:flex-start;flex-direction:column}
main{padding:18px 14px}h1{font-size:32px}.mapa,.resumo{padding:18px}
.lugares{gap:12px}.legenda{font-size:12px;gap:11px}label{font-size:14px}}
"""


def exibir_sala(dados: dict, lugares: tuple) -> str:
    def grade(hora, classe):
        vendidos = dados["vendidas_" + hora]
        poltronas = []
        for posicao in lugares:
            estado = "vendida" if posicao in vendidos else "livre"
            marca = "mudou" if posicao in dados["alteracoes"] else ""
            poltronas.append(
                f'<div class="assento {estado} {marca}" role="img" '
                f'aria-label="{posicao} {estado}" title="{posicao} {estado}">{posicao}</div>'
            )
        return f"""<div class="{classe}">
        <h2>{len(vendidos)} vendidas, {len(lugares) - len(vendidos)} livres</h2>
        <div class="tela">TELA</div><div class="lugares">{''.join(poltronas)}</div></div>"""

    diff = escape(", ".join(dados["alteracoes"]))
    titulos = ("Venda", "Cancelamento", "Conflito", "Correção")
    contagens = "".join(
        f"<div><span>{rotulo}</span><b>{n}</b></div>"
        for rotulo, n in zip(titulos, dados["contagens"].values())
    )
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sala Aurora | Bilheteria segura</title><style>{CSS}</style></head><body>
<main>
<input type="radio" id="antes" name="instante">
<input type="radio" id="agora" name="instante" checked>
<header><div><p class="etiqueta">Cinema fictício &nbsp; / &nbsp; Sala Aurora</p>
<h1>Já dá para reabrir a sala?</h1>
<p>Alterne o horário e confira a poltrona destacada.</p></div>
<div class="opcoes"><label for="antes">18h00</label><label for="agora">18h10</label></div></header>
<div class="grade">
<section class="mapa">
{grade("18h00","antigo")}{grade("18h10","atual")}
<div class="legenda"><span><i></i>Livre</span><span><i class="ocupada"></i>Vendida</span>
<span><i class="borda"></i>Mudou</span></div>
</section>
<section class="resumo">
<p class="etiqueta">Conferência da sessão</p>
<div class="antigo"><h2>{diff} ainda aparece livre</h2>
<p>A cópia das 18h00 está íntegra, mas a venda das 18h07 ficou de fora. Eu interromperia as vendas até reconciliar o mapa.</p></div>
<div class="atual"><h2>{diff} já está vendida</h2>
<p>O mapa das 18h10 inclui a venda das 18h07. Restaurar a versão anterior poderia levar à venda duplicada da poltrona.</p></div>
<hr><p class="etiqueta">Boletim local do turno completo</p>
<div class="totais">{contagens}</div>
<p>{dados['passos_ficticios']} eventos fictícios. O boletim guarda apenas os quatro totais.</p>
<details><summary>O que ficou fora da mensagem?</summary>
<p>A seleção cancelada, o assento corrigido e os horários individuais. O programa recusou o campo extra durante o teste.</p></details>
</section></div><footer><span>Tuane Cristina Quintiliano Fernandes</span>
<span>Simulação local com dados fictícios</span></footer>
</main></body></html>"""
