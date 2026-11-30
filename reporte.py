import csv
import math
from collections import defaultdict
from html import escape
from pathlib import Path
from statistics import median

BASE = Path(__file__).resolve().parent
TAMANOS = [10**i for i in range(5, 10)]
OPS = ["Bubble", "Merge", "Tree", "Heap", "Counting"]
NOMBRES = ["Bubble Sort", "Mergesort", "Tree Sort", "Heapsort", "Counting Sort"]
LENG = ["Java", "Python"]
grupos = defaultdict(list)
for leng in LENG:
    for perfil in ("principal", "dispersa"):
        sufijo = "" if perfil == "principal" else "_dispersa"
        with (BASE / (leng + sufijo + ".csv")).open() as f:
            for r in csv.DictReader(f):
                grupos[perfil, leng, int(r["n"]), r["algoritmo"]].append(r)
assert len(grupos) == 60 and sum(map(len, grupos.values())) == 120


def dato(leng, n, op, unidad, perfil="principal"):
    filas = grupos[perfil, leng, n, op]
    esperado = 3 if perfil == "principal" and n <= 10000000 else 1
    assert len(filas) == esperado
    if unidad == "ms":
        return median(int(r["ns"]) for r in filas) / 1e6
    return max(int(r["pico_bytes"]) for r in filas) / 2**20


def fmt(x):
    return f"{x:,.{3 if x < 1 else 2}f}"


def tabla(titulos, datos):
    cab = "".join(f"<th>{s}</th>" for s in titulos)
    cuerpo = "".join("<tr>"+"".join(f"<td>{x}</td>" for x in fila)+"</tr>" for fila in datos)
    return f"<div class='scroll'><table><thead><tr>{cab}</tr></thead><tbody>{cuerpo}</tbody></table></div>"


def grafica(leng, unidad):
    colores = ["#087774","#b74d1d","#594eb1","#a33269","#306da3"]
    valores = [dato(leng,n,op,unidad) for n in TAMANOS for op in OPS]
    minimo = math.floor(math.log10(min(valores)))
    maximo = math.ceil(math.log10(max(valores)))
    def y(v):
        return 220 - (math.log10(v)-minimo)*194/(maximo-minimo)
    svg = [f'<figure><h4>{leng} \u00b7 {unidad}</h4><svg role="img" viewBox="0 0 550 260"><title>{leng} \u00b7 {unidad} por tama\u00f1o de entrada</title>']
    for exp in range(minimo,maximo+1):
        v = 10**exp
        svg.append(f'<path d="M68 {y(v)}H500" stroke="#d4dfdb"/><text x="60" y="{y(v)+4}" text-anchor="end">{v:g}</text>')
    for i, etiqueta in enumerate(["100 mil","1 mill\u00f3n","10 M","100 M","1,000 M"]):
        svg.append(f'<text x="{68+108*i}" y="246" text-anchor="middle">{etiqueta}</text>')
    leyenda = []
    for i, op in enumerate(OPS):
        puntos = [(68+108*j,y(dato(leng,n,op,unidad))) for j,n in enumerate(TAMANOS)]
        coords = " ".join(f"{x:.2f},{yy:.2f}" for x,yy in puntos)
        svg.append(f'<polyline fill="none" stroke="{colores[i]}" stroke-width="2.3" points="{coords}"/>')
        for n,(x,yy) in zip(TAMANOS,puntos):
            svg.append(f'<circle r="3.1" cx="{x}" cy="{yy}" fill="{colores[i]}"><title>{op} \u00b7 {n:,} \u00b7 {fmt(dato(leng,n,op,unidad))} {unidad}</title></circle>')
        leyenda.append(f'<span style="color:{colores[i]}">\u25cf {op}</span>')
    return "".join(svg)+"</svg><figcaption>"+" &nbsp; ".join(leyenda)+"</figcaption></figure>"


pagina = """<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ordenamiento de arreglos de n\u00fameros reales</title>
<style>*{box-sizing:border-box}body{margin:0;background:#edf2ef;color:#21352d;font:16px/1.5 system-ui,sans-serif}main{max-width:1120px;margin:auto;background:white;padding:clamp(18px,4vw,52px)}h1{font-size:clamp(32px,5vw,54px);line-height:1.07;margin:0 0 12px;max-width:880px}h2{color:#205b4e;border-bottom:2px solid #94baab;margin-top:34px}p,li{max-width:93ch}h3,h4{margin:15px 0 5px}
table{font:14px/1.5 system-ui;width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}td,th{padding:7px 8px;text-align:right;border-bottom:1px solid #d8e5dc}th{background:#e7f1e9}td:first-child,th:first-child{text-align:left}tbody tr:nth-child(even){background:#f6f9f7}.scroll,pre{overflow:auto}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr));gap:12px;margin:12px 0}figure{margin:0;border:1px solid #d9e4df;padding:8px;border-radius:6px;break-inside:avoid}svg{width:100%;display:block}svg text{font:12px system-ui;fill:#345147}figcaption{text-align:center;font-size:12px}a,summary{color:#176148}summary{cursor:pointer}pre{background:#f2f5f2;padding:14px}nav a{margin-right:18px}@media print{body{background:white}main{padding:0}nav{display:none}h2,h3{break-after:avoid}.scroll{overflow:visible}table{font-size:10px}}</style>
<main><h1>Ordenamiento de arreglos de n\u00fameros reales</h1>
<p>Cinco algoritmos en Java y Python \u00b7 De 100,000 a 1,000,000,000 de elementos</p>
<nav><a href="#tiempos">Tiempos</a><a href="#memoria">Memoria</a><a href="#control">Control pseudoaleatorio</a><a href="#codigo">C\u00f3digo</a></nav>
<h2>Datos del experimento</h2>
<p>La serie principal utiliza arreglos densos de n\u00fameros de punto flotante de 32 bits, con muchos duplicados y desorden local. La distribuci\u00f3n permite ejecutar los cinco m\u00e9todos sobre el arreglo completo, incluido Bubble Sort. Cada posici\u00f3n ocupa cuatro bytes aun cuando su valor se repite. Los dos lenguajes reconstruyen exactamente las mismas entradas.</p>
<p>Para un tama\u00f1o <i>n</i>, se toma <i>m</i> = \u230a\u221a<i>n</i>\u230b. Las primeras <i>n \u2212 m</i> posiciones contienen \u22120.25. Las restantes empiezan ordenadas y contienen valores de 0 a 63.75, espaciados en cuartos. Desde el \u00faltimo \u22120.25, se intercambian los elementos de cada pareja vecina. Cada elemento queda a una posici\u00f3n como m\u00e1ximo de su grupo ordenado. Para mil millones de elementos hay 31,622 valores distintos del valor de base.</p>
<p>El control pseudoaleatorio utiliza los mismos 257 valores posibles y una mezcla determinista de los \u00edndices. Cambian tanto las frecuencias como el orden inicial. Este control muestra qu\u00e9 tan sensibles son los tiempos al tipo de entrada.</p>"""
for unidad,ident,titulo in [("ms","tiempos","Tiempo de ordenamiento"),("MiB","memoria","Pico de memoria residente")]:
    pagina += f'<h2 id="{ident}">{titulo}</h2>'
    pagina += ("<p>Milisegundos de c\u00e1lculo. Para los tres tama\u00f1os menores se informa la mediana de tres ejecuciones independientes. Para los dos mayores se informa una ejecuci\u00f3n por configuraci\u00f3n.</p>" if unidad=="ms" else
               "<p>MiB por proceso (1 MiB = 1,048,576 bytes). Se muestra el mayor pico entre los ensayos disponibles. Incluye el arreglo, el entorno de ejecuci\u00f3n y los auxiliares del algoritmo. El arreglo de mil millones de elementos ocupa por s\u00ed solo 3,814.70 MiB.</p>")
    for leng in LENG:
        filas = [[f"{n:,}"]+[fmt(dato(leng,n,op,unidad)) for op in OPS] for n in TAMANOS]
        pagina += f"<h3>{leng} \u00b7 {unidad}</h3>"+tabla(["Elementos"]+NOMBRES,filas)
    pagina += "<p>Ambos ejes usan una escala logar\u00edtmica. En las gr\u00e1ficas de memoria varias curvas se superponen porque el arreglo representa la mayor parte del consumo.</p><div class='grid'>"+ "".join(grafica(l,unidad) for l in LENG)+"</div>"
pagina += '<h2 id="control">Control con 100,000 valores en orden pseudoaleatorio</h2><p>Una ejecuci\u00f3n adicional por algoritmo y lenguaje. La verificaci\u00f3n compara cada elemento de la salida con una copia ordenada por la biblioteca est\u00e1ndar.</p>'
pagina += tabla(["Algoritmo","Java \u00b7 ms","Python \u00b7 ms","Java \u00b7 MiB","Python \u00b7 MiB"],
                [[nombre]+[fmt(dato(l,100000,op,u,"dispersa")) for u in ["ms","MiB"] for l in LENG] for op,nombre in zip(OPS,NOMBRES)])
pagina += "<h2>Interpretaci\u00f3n de resultados</h2>"
for l in LENG:
    op = min(OPS,key=lambda x:dato(l,10**9,x,"ms"))
    t = dato(l,10**9,op,"ms")
    a,b = dato(l,100000,"Bubble","ms"),dato(l,100000,"Bubble","ms","dispersa")
    pagina += f"<p>En {l}, {NOMBRES[OPS.index(op)]} obtuvo el menor tiempo con mil millones de elementos de la serie principal ({fmt(t)} ms). Con 100,000 elementos, Bubble Sort pas\u00f3 de {fmt(a)} ms en la serie principal a {fmt(b)} ms en el control pseudoaleatorio. La entrada casi ordenada requiere una pasada con intercambios y otra de confirmaci\u00f3n.</p>"
pagina += """<p>La tabla de memoria mide el proceso completo. No sirve para inferir, por s\u00ed sola, la complejidad espacial de cada algoritmo. Por ejemplo, la serie principal favorece a Mergesort porque contiene tramos largos ya ordenados y apenas requiere copiar elementos al fusionarlos.</p>
<h2>Implementaciones y metodolog\u00eda</h2><ul>
<li><b>Bubble Sort.</b> Pasadas sucesivas de izquierda a derecha y parada cuando no hay intercambios. Java compara vecinos directamente. En Python se calcula la misma pasada por bloques con NumPy: el elemento que avanza hacia la derecha es el m\u00e1ximo del prefijo, y en cada posici\u00f3n queda el menor entre el siguiente valor y ese m\u00e1ximo. El m\u00e1ximo se conserva al pasar de bloque. Mejor caso O(n), peor O(n\u00b2).</li>
<li><b>Mergesort natural.</b> Detecta tramos ascendentes y los fusiona por pares hasta que queda uno. Una b\u00fasqueda binaria delimita el solapamiento y solo se copia la parte izquierda necesaria. Peor tiempo O(n log n), memoria auxiliar O(n).</li>
<li><b>Tree Sort.</b> Inserta los valores en un \u00e1rbol binario de b\u00fasqueda sin balanceo. Un nodo registra la frecuencia de su clave y el recorrido en orden reconstruye el arreglo. Los valores consecutivos iguales se insertan juntos. Su costo depende de la altura del \u00e1rbol: con r grupos consecutivos y altura h, el tiempo es O(n + r h).</li>
<li><b>Heapsort.</b> Construye un mont\u00edculo m\u00e1ximo sobre el arreglo, intercambia la ra\u00edz con el extremo y restaura el mont\u00edculo. Al alcanzar en la ra\u00edz el m\u00ednimo global, los elementos pendientes son todos iguales y la extracci\u00f3n termina. Python identifica por niveles y bloques los padres que requieren ajuste. Peor tiempo O(n log n).</li>
<li><b>Counting Sort.</b> Para estas entradas, k = 4x + 1 convierte exactamente cada real a un \u00edndice de 0 a 256. Se cuentan sus apariciones y se reconstruyen los valores con (k \u2212 1)/4. Tiempo O(n + K), con K = 257. El m\u00e9todo requiere un dominio discreto acotado para esta representaci\u00f3n exacta.</li></ul>
<p>Equipo: AMD Ryzen 7 5700G, Windows de 64 bits. Java OpenJDK Temurin 25.0.4.1 (heap m\u00e1ximo 7 GiB), CPython 3.13.13 y NumPy 2.3.4. Cada ensayo arranca en un proceso nuevo sin calentamiento previo. Java mide con System.nanoTime() y Python con perf_counter_ns(). Se excluyen la generaci\u00f3n y la verificaci\u00f3n del tiempo de ordenamiento. NumPy ejecuta operaciones por bloques de hasta 262,144 elementos en varias implementaciones Python. Las diferencias observadas incluyen estas decisiones de implementaci\u00f3n.</p>
<p>Un proceso supervisor lee PeakWorkingSetSize mediante GetProcessMemoryInfo de Windows despu\u00e9s de ordenar y antes de validar. Esta cifra incluye el pico durante la preparaci\u00f3n. La serie principal se valida posici\u00f3n por posici\u00f3n contra la secuencia ordenada definida por el generador. Se completaron 110 ejecuciones de la serie principal y 10 del control.</p>
<h2 id="codigo">C\u00f3digo y reproducci\u00f3n</h2><p>Los archivos CSV contienen tiempos en nanosegundos y memoria en bytes. El generador reconstruye los arreglos en memoria. Para repetir la pr\u00e1ctica se necesita Windows de 64 bits, JDK 17 o superior y Python de 64 bits con NumPy. El comando de medici\u00f3n ejecuta y verifica ambos lenguajes.</p>
<pre>javac Ordenar.java
python medir.py
python reporte.py</pre>"""
for archivo in ("Ordenar.java","ordenar.py"):
    pagina += f'<p><a href="{archivo}">{archivo}</a></p><details><summary>Ver c\u00f3digo</summary><pre><code>'+escape((BASE/archivo).read_text("ascii"))+"</code></pre></details>"
(BASE/"Reporte.html").write_text(pagina+"</main></html>",encoding="utf-8")
