"""CAYA icon family — solid, single ink (#1F3021), soft hand-cut edge, drawn on a 300×300 canvas
with the artwork inside ~70–230 like the original set."""
import os
INK = "#1F3021"
OUT = os.path.dirname(os.path.abspath(__file__)) + "/svg"
os.makedirs(OUT, exist_ok=True)

FILTER = ('<filter id="w" filterUnits="userSpaceOnUse" x="0" y="0" width="300" height="300">'
          # 1) wobble grande: formas tortas, como cortadas à tesoura
          '<feTurbulence type="fractalNoise" baseFrequency="0.016" numOctaves="2" seed="{seed}" result="n1"/>'
          '<feDisplacementMap in="SourceGraphic" in2="n1" scale="{wob}" xChannelSelector="R" yChannelSelector="G" result="d1"/>'
          # 2) bordo áspero: pequenas mordidas no contorno
          '<feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves="2" seed="{seed2}" result="n2"/>'
          '<feDisplacementMap in="d1" in2="n2" scale="1.2" xChannelSelector="R" yChannelSelector="G" result="d2"/>'
          # 3) tinta: desfoca e volta a cortar, arredonda as farpas como carimbo
          '<feGaussianBlur in="d2" stdDeviation="0.8" result="b"/>'
          '<feComponentTransfer in="b"><feFuncA type="table" tableValues="0 0 1 1"/></feComponentTransfer></filter>')

def svg(name, body, holes="", seed=3):
    import random
    r = random.Random(seed * 7919)
    rot = r.uniform(-1, 1)            # cada ícone ligeiramente torto
    sc = r.uniform(0.99, 1.01)
    wob = r.uniform(3, 4)
    """body: shapes painted in ink; holes: shapes cut out (drawn black in a mask)."""
    mask = ""
    g_mask = ""
    if holes:
        mask = f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="300" height="300"><rect width="300" height="300" fill="#fff"/><g fill="#000" stroke="#000">{holes}</g></mask>'
        g_mask = ' mask="url(#m)"'
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300" width="300" height="300">'
         f'<title>{name}</title><defs>{FILTER.format(seed=seed, seed2=seed + 17, wob=f'{wob:.1f}')}{mask}</defs>'
         f'<g filter="url(#w)"><g transform="rotate({rot:.1f} 150 150) translate(150 150) scale({sc:.3f}) translate(-150 -150)"><g{g_mask} fill="{INK}" stroke="{INK}" stroke-linecap="round" stroke-linejoin="round" stroke-width="0">{body}</g></g></g></svg>')
    open(f"{OUT}/{name}.svg", "w").write(s)

L = lambda d, w=22: f'<path d="{d}" fill="none" stroke-width="{w}"/>'

I = {}
# ---------- Viagem e destinos
I["mala"] = (
    '<rect x="72" y="104" width="156" height="114" rx="20"/>' + L("M122 104 V88 Q122 76 134 76 H166 Q178 76 178 88 V104", 15) +
    '<circle cx="96" cy="226" r="9"/><circle cx="204" cy="226" r="9"/>',
    L("M116 122 V200", 10) + L("M184 122 V200", 10))
I["passaporte"] = (
    '<rect x="88" y="64" width="124" height="172" rx="16"/>',
    '<circle cx="150" cy="138" r="32" fill="none" stroke-width="10"/>' + L("M118 138 H182", 8) + L("M150 106 Q132 138 150 170", 8) + '<rect x="120" y="192" width="60" height="12" rx="6" stroke-width="0"/>')
I["bilhete"] = (
    '<rect x="66" y="96" width="168" height="108" rx="16"/>',
    '<circle cx="66" cy="150" r="17"/><circle cx="234" cy="150" r="17"/>' + "".join(f'<rect x="164" y="{y}" width="8" height="12" rx="4" stroke-width="0"/>' for y in (110, 132, 154, 176)) +
    '<rect x="92" y="122" width="52" height="12" rx="6" stroke-width="0"/><rect x="92" y="146" width="36" height="12" rx="6" stroke-width="0"/>')
I["navio"] = (
    '<path d="M58 168 H242 L216 220 Q150 236 84 220 Z"/><rect x="98" y="126" width="104" height="48" rx="10"/><rect x="136" y="88" width="30" height="44" rx="7"/>',
    '<circle cx="122" cy="148" r="8"/><circle cx="152" cy="148" r="8"/><circle cx="182" cy="148" r="8"/>')
I["comboio"] = (
    '<rect x="88" y="66" width="124" height="138" rx="28"/>' + L("M112 206 L92 234", 15) + L("M188 206 L208 234", 15),
    '<rect x="106" y="90" width="88" height="50" rx="12" stroke-width="0"/><circle cx="118" cy="172" r="10"/><circle cx="182" cy="172" r="10"/>')
I["carro"] = (
    '<path d="M58 178 Q58 152 84 150 L108 112 Q114 102 128 102 H174 Q188 102 194 112 L218 150 Q244 152 244 178 V196 Q244 208 232 208 H70 Q58 208 58 196 Z"/>'
    '<circle cx="98" cy="212" r="20"/><circle cx="202" cy="212" r="20"/>',
    '<path d="M124 118 H146 V146 H106 Z" stroke-width="0"/><path d="M156 118 H178 L196 146 H156 Z" stroke-width="0"/>'
    '<circle cx="98" cy="212" r="27" fill="none" stroke-width="8"/><circle cx="202" cy="212" r="27" fill="none" stroke-width="8"/>')
I["praia"] = (
    '<path d="M78 146 A72 72 0 0 1 222 146 Z"/>' + L("M150 146 V214", 13) + L("M66 226 Q108 210 150 226 T234 226", 14) + '<circle cx="232" cy="78" r="17"/>',
    "")
I["sol"] = (
    '<circle cx="150" cy="150" r="40"/>' + "".join(L(f"M{150+62*c:.0f} {150+62*s:.0f} L{150+84*c:.0f} {150+84*s:.0f}", 15) for c, s in
        [(1,0),(0.707,0.707),(0,1),(-0.707,0.707),(-1,0),(-0.707,-0.707),(0,-1),(0.707,-0.707)]),
    "")
I["cidade"] = (
    '<rect x="66" y="128" width="54" height="100" rx="8"/><rect x="124" y="74" width="56" height="154" rx="8"/><rect x="184" y="110" width="50" height="118" rx="8"/>',
    "".join(f'<rect x="{x}" y="{y}" width="14" height="14" rx="3" stroke-width="0"/>' for x, y in
            [(86,148),(86,178),(136,96),(156,96),(136,126),(156,126),(136,156),(156,156),(202,132),(202,162)]))
I["globo"] = (
    '<circle cx="150" cy="150" r="82"/>',
    '<ellipse cx="150" cy="150" rx="34" ry="82" fill="none" stroke-width="10"/>' + L("M68 150 H232", 10) + L("M84 108 Q150 124 216 108", 9) + L("M84 192 Q150 176 216 192", 9))
I["localizacao"] = (
    '<path d="M150 238 C108 192 84 160 84 124 A66 66 0 0 1 216 124 C216 160 192 192 150 238 Z"/>',
    '<circle cx="150" cy="124" r="25"/>')
I["bussola"] = (
    '<circle cx="150" cy="150" r="82"/>',
    '<path d="M150 88 L172 150 L150 212 L128 150 Z" stroke-width="0"/>')
I["camara"] = (
    '<rect x="62" y="98" width="176" height="124" rx="24"/><rect x="112" y="78" width="76" height="34" rx="11"/>',
    '<circle cx="150" cy="162" r="40"/><circle cx="208" cy="122" r="8"/>')
I["camara"] = (I["camara"][0] + '<circle cx="150" cy="162" r="25"/>', '<circle cx="150" cy="162" r="40" fill="none" stroke-width="10"/><circle cx="208" cy="122" r="8"/>')
I["presente"] = (
    '<rect x="74" y="136" width="152" height="92" rx="12"/><rect x="64" y="104" width="172" height="38" rx="12"/>' +
    L("M150 104 C126 58 92 92 150 104", 14) + L("M150 104 C174 58 208 92 150 104", 14),
    '<rect x="142" y="104" width="16" height="124" stroke-width="0"/>')
I["calendario"] = (
    '<rect x="68" y="84" width="164" height="148" rx="22"/>' + L("M112 64 V100", 16) + L("M188 64 V100", 16),
    '<rect x="68" y="122" width="164" height="8" stroke-width="0"/>' + "".join(f'<rect x="{x}" y="{y}" width="26" height="24" rx="6" stroke-width="0"/>' for x, y in
        [(92,146),(137,146),(182,146),(92,186),(137,186)]))
I["relogio"] = (
    '<circle cx="150" cy="150" r="74" fill="none" stroke-width="20"/>' + L("M150 150 V104", 16) + L("M150 150 L182 170", 16),
    "")
I["aviao-partida"] = None  # covered by voos.png
del I["aviao-partida"]
# ---------- Contacto
I["telefone"] = (
    '<path d="M98 72 Q84 74 80 92 Q74 132 112 182 Q152 230 204 226 Q222 224 226 208 L230 186 Q232 174 220 170 L188 160 Q178 158 172 166 L162 180 Q128 162 116 130 L130 120 Q138 114 136 104 L128 76 Q124 66 112 68 Z"/>',
    "")
I["email"] = (
    '<rect x="62" y="92" width="176" height="122" rx="18"/>',
    L("M76 108 L150 164 L224 108", 13))
I["mensagem"] = (
    '<rect x="62" y="76" width="176" height="124" rx="32"/><path d="M108 192 L92 236 L148 196 Z"/>',
    '<circle cx="114" cy="138" r="11"/><circle cx="150" cy="138" r="11"/><circle cx="186" cy="138" r="11"/>')
I["suporte"] = (
    L("M88 168 V150 A62 62 0 0 1 212 150 V168", 18) + '<rect x="70" y="146" width="36" height="62" rx="16"/><rect x="194" y="146" width="36" height="62" rx="16"/>' +
    L("M212 208 Q210 228 176 230", 11) + '<rect x="146" y="220" width="34" height="20" rx="10"/>',
    "")
I["pessoa"] = (
    '<circle cx="150" cy="96" r="30"/><path d="M98 228 Q98 140 150 140 Q202 140 202 228 Z"/>',
    "")
I["grupo"] = (
    '<circle cx="150" cy="92" r="26"/><path d="M106 224 Q106 140 150 140 Q194 140 194 224 Z"/>'
    '<circle cx="90" cy="114" r="19"/><path d="M56 224 Q56 160 90 156 Q104 156 112 162 Q98 184 98 224 Z"/>'
    '<circle cx="210" cy="114" r="19"/><path d="M244 224 Q244 160 210 156 Q196 156 188 162 Q202 184 202 224 Z"/>',
    "")
# ---------- Reserva e pagamento
I["pagamento"] = (
    '<rect x="62" y="92" width="176" height="120" rx="18"/>',
    '<rect x="62" y="116" width="176" height="24" stroke-width="0"/><rect x="84" y="170" width="44" height="16" rx="8" stroke-width="0"/>')
I["coracao"] = (
    '<path d="M150 226 C84 182 62 150 62 118 Q62 80 100 76 Q132 74 150 104 Q168 74 200 76 Q238 80 238 118 C238 150 216 182 150 226 Z"/>',
    "")
I["estrela"] = (
    '<path d="M150 70 L172 124 L230 128 L186 166 L200 222 L150 192 L100 222 L114 166 L70 128 L128 124 Z" stroke-width="14"/>',
    "")
# ---------- Interface
I["pesquisa"] = ('<circle cx="134" cy="134" r="50" fill="none" stroke-width="24"/>' + L("M172 172 L222 222", 30), "")
I["menu"] = (L("M80 108 H220") + L("M80 150 H220") + L("M80 192 H220"), "")
I["fechar"] = (L("M92 92 L208 208", 24) + L("M208 92 L92 208", 24), "")
I["seta-direita"] = (L("M78 150 H214", 22) + L("M168 104 L214 150 L168 196", 22), "")
I["seta-esquerda"] = (L("M222 150 H86", 22) + L("M132 104 L86 150 L132 196", 22), "")
I["seta-externa"] = (L("M92 208 L204 96", 22) + L("M120 96 H204 V180", 22), "")
I["mais"] = (L("M150 82 V218", 24) + L("M82 150 H218", 24), "")
I["menos"] = (L("M82 150 H218", 24), "")
I["visto"] = ('<circle cx="150" cy="150" r="82"/>', L("M112 152 L138 178 L190 120", 18))
I["informacao"] = ('<circle cx="150" cy="150" r="82"/>', '<circle cx="150" cy="108" r="12"/><rect x="139" y="134" width="22" height="70" rx="11" stroke-width="0"/>')
I["alerta"] = ('<path d="M150 66 L238 222 H62 Z" stroke-width="22"/>', '<rect x="140" y="118" width="20" height="62" rx="10" stroke-width="0"/><circle cx="150" cy="200" r="11"/>')
I["filtro"] = (L("M74 102 H226", 14) + L("M74 150 H226", 14) + L("M74 198 H226", 14) +
               '<circle cx="114" cy="102" r="20"/><circle cx="190" cy="150" r="20"/><circle cx="132" cy="198" r="20"/>', "")

for k, (body, holes) in I.items():
    svg(k, body, holes, seed=(sum(map(ord, k)) % 50) + 1)
print(len(I), "icons:", ", ".join(I))
