from pathlib import Path
from PIL import Image,ImageDraw
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, Color
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
import re, io
P=Path(__file__).resolve().parents[1]; out=P/'documentacion/TARRACO_V1_0_MANUAL_ATLAS.pdf'
for n,f in [('L','Lato-Regular'),('B','Lato-Bold'),('H','Lato-Heavy')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/lato/'+f+'.ttf'))
pdfmetrics.registerFont(TTFont('R','/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'))
W,H=A4; M=40; C=canvas.Canvas(str(out),pagesize=A4,pageCompression=1); C.setTitle('TARRACO — V1.0 | Manual, atlas y memoria técnica');C.setAuthor('Tony C. Ware');C.setSubject('ZX Spectrum 128K · edición definitiva 2026')
ink='#172332'; grey='#536071'; gold='#b88131'; red='#b51b48'; cream='#f7f5ef'; dark='#101722'; page=0

def text(x,y,s,size=11,font='L',color=ink):C.setFont(font,size);C.setFillColor(HexColor(color));C.drawString(x,y,s)
def right(x,y,s,size=10,font='L',color=grey):C.setFont(font,size);C.setFillColor(HexColor(color));C.drawRightString(x,y,s)
def para(s,x,y,w=W-80,size=12,leading=17,color=ink,font='L'):
 st=ParagraphStyle('p',fontName=font,fontSize=size,leading=leading,textColor=HexColor(color),spaceAfter=0);p=Paragraph(s,st);_,h=p.wrap(w,1000);assert y-h>=45,(page,s[:40],y,h);p.drawOn(C,x,y-h);return y-h

def image(p,x,y,w,h,nearest=False,matte='#000000'):
 im=Image.open(p) if not isinstance(p,Image.Image) else p.copy(); im=im.convert('RGBA');bg=Image.new('RGBA',im.size,matte);bg.alpha_composite(im);im=bg.convert('RGB');iw,ih=im.size;scale=min(w/iw,h/ih);dw,dh=iw*scale,ih*scale
 if nearest:im=im.resize((max(iw,int(dw*3)),max(ih,int(dh*3))),Image.Resampling.NEAREST)
 C.drawImage(ImageReader(im),x+(w-dw)/2,y+(h-dh)/2,dw,dh);return dw,dh

def head(section,title,sub=''):
 global page;page+=1; C.setPageSize(A4);C.setFillColor(HexColor(cream));C.rect(0,0,W,H,fill=1,stroke=0);C.setFillColor(HexColor(dark));C.rect(0,H-8,W,8,fill=1,stroke=0);C.setFillColor(HexColor(red));C.rect(M,H-43,30,4,fill=1,stroke=0);text(M+40,H-46,'TARRACO  /  '+section.upper(),10,'B',grey);right(W-M,H-46,'ZX SPECTRUM 128K  ·  V1.0',9,'B');text(M,H-91,title,27,'R');
 if sub:para(sub,M,H-108,size=10.5,leading=14,color=grey)
 C.setStrokeColor(HexColor('#d9d4c9'));C.line(M,49,W-M,49);text(M,32,'TONY C. WARE  /  © 2026',9,'B',grey);right(W-M,32,f'{page:02}',10,'B');C.bookmarkPage('p'+str(page));C.addOutlineEntry(title,'p'+str(page),0,False)

def end():C.showPage()
def art(p,title):
 global page;page+=1;im=Image.open(p).convert('RGB');iw,ih=im.size;pw=W;ph=pw*ih/iw;C.setPageSize((pw,ph));C.bookmarkPage('p'+str(page));C.addOutlineEntry(title,'p'+str(page),0,False);b=io.BytesIO();im.save(b,format='JPEG',quality=96,subsampling=0);b.seek(0);C.drawImage(ImageReader(b),0,0,pw,ph);end()
def rule(y):C.setStrokeColor(HexColor('#d9d4c9'));C.line(M,y,W-M,y)
def block(y,title,s):text(M,y,title,13,'B',red);return para(s,M,y-10,size=12,leading=17)-27
def figure(p,x,y,w,h,label,nearest=True):
 C.setFillColor(HexColor('#111722'));C.rect(x,y,w,h,fill=1,stroke=0);image(p,x,y,w,h,nearest);para(label,x,y-6,w,size=9.5,leading=12,color=grey)
def pair(p1,p2,labels,y=420,h=185):
 w=(W-2*M-15)/2;figure(p1,M,y,w,h,labels[0]);figure(p2,M+w+15,y,w,h,labels[1])
cap=P/'capturas';assets=P/'assets'; official=P/'arte_oficial';cover=next(official.glob('*CARATULA*'));sheet=next(official.glob('*INDUSTRIAL*'))
art(cover,'Carátula oficial')
head('Edición definitiva','PASADO MILENARIO.','Manual de juego · atlas visual · memoria de desarrollo');text(M,H-150,'GUERRA DEL FUTURO.',25,'R',red)
y=H-191;y=para('TARRACO es un arcade de desplazamiento vertical para ZX Spectrum 128K. La ciudad de Tarragona y su paisaje monocromo son el escenario de una guerra retrofuturista entre la E.D.F. e IMPERIUM.',M,y,size=14,leading=20)-32
for n,t in [('03','Historia y misión'),('04–05','Instrucciones, reglas y pilotaje'),('06–07','Sol-Invictus y ficha industrial oficial'),('08–12','Atlas de enemigos, jefe y efectos'),('13–14','Interfaz, pantallas y victoria'),('15–18','Mapa completo de Tarragona'),('19–22','Arquitectura, sonido, construcción y validación'),('23','Créditos y cierre')]:
 text(M,y,n,12,'B',red);text(M+66,y,t,12,'B');y-=33
rule(y+8);para('Edición 1.0 · Noviembre de 2026. El ejecutable es idéntico al de la V0.7.7 aprobada. Las imágenes de juego proceden de datos y pantallas nativas; no se utilizan mockups.',M,y-12,size=10.5,leading=15,color=grey);end()
head('Historia','1995. El futuro ha llegado.','Relato original del autor · correcciones ortográficas y tipográficas.');y=H-151
for i,p in enumerate((P/'documentacion/HISTORIA.txt').read_text().strip().split('\n\n')):
 y=para(p,M,y,size=15 if i==0 else 12.5,leading=21 if i==0 else 18,font='B' if i in (0,6) else 'L',color=red if i in (0,6) else ink)-17
figure(cap/'carga.png',M,100,250,187.5,'Pantalla de carga oficial, 256 × 192 píxeles.');para('IMPERIUM emerge de la historia de la propia ciudad. La E.D.F. envía su prototipo de interceptor SOL-INVICTUS para recuperar el cielo de la Costa Daurada.',M+270,272,W-M-(M+270),11,16);end()
head('Manual','Preparados para despegar','Requisitos, carga y controles de la edición final.');y=H-151
for t,s in [('01  /  Cargar','Seleccionar ZX Spectrum 128K en Fuse. Abrir TARRACO_128_V1_0.tap y arrancar la cinta si es necesario con LOAD "". Esperar la carga y pulsar SPACE o FIRE para pasar al título.'),('02  /  Empezar','Pulsar SPACE o FIRE en el título. LEGIO AETERNA se detiene inmediatamente al iniciar la partida.'),('03  /  Pilotar','Mover el interceptor con Q (arriba), A (abajo), O (izquierda), P (derecha). SPACE dispara. También es compatible con joystick Kempston; se detecta automáticamente.'),('04  /  Ajustar el scroll','Teclas 1, 2 y 3: rápido, normal y lento. El ritmo normal es el previsto para el juego. El borde de la pantalla permanece negro.')]:y=block(y,t,s)
figure(cap/'titulo.png',M,100,330,247.5,'Título oficial: pantalla real del juego.');para('El TAP es el archivo destinado a jugar. El SNA solo se conserva para comprobaciones técnicas.',M+347,295,W-M-(M+347),10.5,15,color=grey);end()
head('Manual','Duro, pero justo','Sistema de combate, puntuación y supervivencia.');y=H-148
for t,s in [('Tres vidas','El marcador comienza en 03. Cada impacto fatal provoca una explosión de seis cuadros, seguida de dos segundos de recuperación y de invulnerabilidad temporal al reaparecer.'),('Disparo continuo','Mantener el botón de fuego para lanzar hasta cuatro proyectiles básicos simultáneos. La cadencia está limitada a siete iteraciones. Las mejoras cambian el arma a doble o triple disparo, con un límite adaptado de proyectiles.'),('Mejoras y puntos','Recoger los power-ups al aparecer en el campo. La mejora aumenta el nivel del arma hasta un máximo de dos mejoras; una recogida adicional otorga puntos. Las bajas normales suman 100 puntos; el jefe concede una bonificación.'),('Objetivo','Superar las formaciones aéreas y las defensas terrestres, destruir la nodriza de IMPERIUM y alcanzar TARRACO VICTRIX. Tras la intermisión de victoria, comienza una nueva vuelta.'),('Fin de partida','Al perder la última vida se completa la secuencia de destrucción y aparece GAME OVER durante tres segundos, antes de regresar al título.')]:y=block(y,t,s)
figure(P/'hud_preview_native.png',M,89,80,240,'HUD final.');figure(cap/'partida_0310.png',M+100,104,300,225,'Captura de juego: marcador y escenario en funcionamiento.');end()
head('Atlas · protagonista','SOL-INVICTUS','Interceptor de la E.D.F. · diseño industrial y adaptación al Spectrum.');pair(P/'nave_mono.png',P/'nave_motor_frame2.png',['Fotograma base · 24 × 24.','Segundo fotograma de motores · 24 × 24.'],y=490,h=166)
figure(P/'mascara_opacidad.png',M,316,130,130,'Máscara de opacidad.');para('El sprite se mantiene en monocromo con silueta opaca. El motor conserva las alas y el fuselaje, alternando el detalle de propulsión. Los desplazamientos de un píxel requieren máscaras prediseñadas para la alineación horizontal.',M+148,444,W-M-(M+148),12,17)
figure(cap/'partida_0085.png',M,78,300,225,'El SOL-INVICTUS sobre la costa: captura de memoria de pantalla.');para('Movimiento nominal: cinco píxeles por cada cuatro iteraciones, un 25 % más que la V0.7.6. El límite de pantalla permanece inalterado.',M+319,280,W-M-(M+319),11,16);end()
art(sheet,'SOL-INVICTUS · ficha industrial oficial')
head('Atlas · adversarios','La fuerza de IMPERIUM','Sprites definitivos integrados en el banco 7. Las ampliaciones conservan el píxel original.');A=assets/'ENEMIGOS'
for i,(name,desc,count) in enumerate([('ORBIS','Unidad circular. Dos cuadros de rotación; serpientes y curvas.',2),('FALX','Caza de alas rígidas. Dos cuadros de propulsión; pinzas y diagonales.',2),('TITAN','Unidad pesada de 24 × 24. Ataques de incursión y escolta.',2),('BASTION','Torreta de 16 × 16. Cuatro orientaciones cardinales, fuego dirigido.',4)]):
 y=H-162-i*150;text(M,y,name,16,'B',red);para(desc,M,y-9,205,11,15);size=64 if count==4 else 88
 for j in range(count):image(A/f'{name.lower()}_{j}.png',M+215+j*(size+5),y-84,size,size,True,'#444444')
 rule(y-106)
end()
head('Atlas · formaciones','Ataque aire-tierra','Doce formaciones y ocho emplazamientos de defensa terrestre.');figure(cap/'partida_0170.png',M,465,250,187.5,'Captura del recorrido costero.');figure(cap/'partida_0539.png',M+265,465,250,187.5,'Avance sobre el paisaje urbano.');y=para('El sistema utiliza cuatro plazas simultáneas de enemigo. Cuando se aproxima un emplazamiento BASTION, reserva temporalmente la cuarta plaza para permitir que la defensa terrestre conviva con la formación aérea. La torreta permanece anclada al mapa y orienta el cañón hacia el jugador.',M,425,size=12,leading=18)-18
figure(P/'ground_072_preview.png',M,190,W-2*M,140,'Ocho posiciones de defensa seleccionadas sobre el mapa real.');para('La combinación de oleadas, proyectiles y torretas busca un ritmo arcade sin sacrificar la legibilidad. El número de entidades se limita por diseño para proteger la fluidez en Z80.',M,153, size=11.5,leading=16);end()
head('Atlas · jefe','Nodriza de IMPERIUM','Fortaleza estática; núcleo protegido por cuatro torretas.');figure(assets/'NODRIZA/sprite_rgba.png',M,350,W-2*M,310,'Sprite original de la nodriza · 128 × 80 píxeles.');y=para('El scroll se detiene al alcanzar el final del mapa. La nodriza dispone de cuatro BASTION laterales, cada uno con seis impactos de resistencia. El núcleo no puede recibir daño hasta eliminar las cuatro defensas. Una vez expuesto, requiere 24 impactos independientes.',M,310,size=12.5,leading=18)-20
for t,s in [('Defensa','Cuatro fuentes de fuego dirigido.'),('Contraataque','Abanicos, cortinas escalonadas y ventanas de respuesta.'),('Furia','Proyectiles romboidales, fuego cruzado y ráfagas rápidas.')]:text(M,y,t,12,'B',red);y=para(s,M+120,y+9,W-2*M-120,11,15)-18
end()
head('Atlas · jefe','Tres fases de combate','Pantallas obtenidas con el renderizador Z80 y estados de prueba preparados.');
for i,(t,s) in enumerate([('I · Defensa perimetral','Torretas laterales activas y fuego dirigido.'),('II · Contraataque','Núcleo expuesto; abanicos y cortinas.'),('III · Furia final','Patrones cruzados y proyectiles romboidales.')]):
 y=H-340-i*206;figure(cap/f'nodriza_fase_{i+1}.png',M,y,240,180,'Pantalla nativa · fase '+str(i+1));text(M+258,y+149,t,14,'B',red);para(s,M+258,y+135,W-2*M-258,11.5,16)
end()
head('Atlas · efectos','Impacto y destrucción','Recursos reales del motor de sprites y sonido.');
for i in range(6):image(P/f'explosion075_{i}.png',M+i*84,H-252,75,75,True,'#333333');text(M+i*84,H-266,f'{i+1:02}',10,'B',grey)
y=para('Seis cuadros de 24 × 24 píxeles: destello, expansión, dispersión y desaparición. La destrucción de la nave tiene prioridad; se reserva una explosión gráfica simultánea por presupuesto de CPU. La nodriza dispara siete explosiones sucesivas y desaparece antes de la intermisión.',M,H-285,size=12,leading=17)-22
figure(P/'bullet_preview.png',M,260,W-2*M,190,'Comparativa de las bolas normales: se adoptó el modelo de aro grueso y núcleo negro.');
for i in range(2):image(assets/'POWERUP'/f'power_{i}.png',M+i*80,110,66,66,True,'#444444')
para('Power-up: dos cuadros de 16 × 16. Las bolas enemigas normales ocupan 8 × 8 píxeles; en la furia del jefe se utiliza una variante romboidal.',M+170,181,W-2*M-170,11.5,16);end()
head('Atlas · interfaz','HUD y tipografía','Marcador lateral de 64 × 192 píxeles, amarillo normal sobre negro.');figure(P/'hud_preview_native.png',M,120,168,504,'HUD con seis dígitos de puntos y dos de vidas.');para('El panel conserva íntegra la ilustración del legionario. Los dos recuadros se actualizan de forma independiente, sin escribir sobre el arte original.',M+190,H-153,W-2*M-190,12,17)
figure(assets/'FUENTE/SHEET_8x8.png',M+190,390,W-2*M-190,162,'Banco de tipografía romana original, caracteres de 8 × 8.');para('La ventana de juego mide 192 × 192 píxeles. El contraste del mapa y las unidades es monocromo brillante; la identidad cromática se concentra en el HUD y las pantallas de presentación.',M+190,345,W-2*M-190,12,17);end()
head('Atlas · pantallas','TARRACO VICTRIX','Presentación y desenlace · pantallas SCR originales.');pair(cap/'carga.png',cap/'titulo.png',['Carga · pantalla original.','Título · LEGIO AETERNA.'],y=480,h=185);pair(cap/'game_over.png',cap/'victoria.png',['GAME OVER · rojo brillante, 3 s.','TARRACO VICTRIX · intermisión de victoria.'],y=220,h=185);para('La victoria muestra la pantalla oficial durante tres segundos y abre otra vuelta. GAME OVER devuelve el juego al título. La música se reserva a la presentación; el combate emplea solo efectos AY.',M,160, size=12,leading=17);end()
# full map, 8 exact consecutive strips, bottom-to-top playing direction
mp=Image.open(P/'map.png').convert('RGB');assert mp.size==(192,4664)
for i in range(4):
 head('Atlas · mapa',f'Tarragona · tramo {i+1:02} / 04','Mapa real completo · recorrido de abajo hacia arriba · dos franjas consecutivas por página.')
 for j in range(2):
  k=i*2+j; hi=4664-k*583;lo=hi-583;im=mp.crop((0,lo,192,hi));x=M+31+j*245; y=83;w=192;h=583
  text(x,y+h+15,f'FRANJA {k+1:02}  ·  Y {lo}–{hi-1}',10,'B',grey);image(im,x,y,w,h,True);C.setStrokeColor(HexColor(red));C.line(x-9,y+8,x-9,y+h-8);C.line(x-9,y+h-8,x-13,y+h-16);C.line(x-9,y+h-8,x-5,y+h-16)
 end()
head('Memoria técnica','Arquitectura 128K','Z80 · doble pantalla · mapa bancarizado.');y=H-148
for t,s in [('Mapa','192 × 4.664 píxeles. 583 filas de tiles de 8 píxeles, 30 diccionarios y cinco bancos (0, 1, 3, 4 y 6). El recorrido se reconstruye desde sus diccionarios y tablas de índices.'),('Composición','Anillo de fondo de 4.608 bytes en RAM fija. Sprites con máscaras, composición temporal y restauración inversa del fondo. La pantalla oculta prepara por adelantado el siguiente desplazamiento.'),('Pantallas','Bancos 5 y 7; el bitmap del área de juego ocupa 24 columnas y el HUD otras 8. El scroll normal avanza un píxel cada cinco iteraciones.'),('Distribución de memoria','Banco 2: código fijo de 15.798 bytes, pila y gestor IM2. Banco 5: pantalla, anillo y recursos inferiores. Banco 7: pantalla alterna, enemigos, nodriza, victoria y música del título.'),('Rendimiento','El diseño prioriza la reducción de picos de trabajo. El renderizado completo sigue disponible como respaldo; no se ha medido una tasa real constante de 50 fps. Los tiempos de recuperación y sonido utilizan interrupciones.')]:y=block(y,t,s)
end()
head('Memoria técnica','LEGIO AETERNA','Tema original · 136,36 BPM · Re frigio dominante.');y=H-148
for t,s in [('Canal A','Melodía modal de carácter épico.'),('Canal B','Arpegios electrónicos y respuesta melódica.'),('Canal C','Bajo pulsante y transitorio de ruido de percusión.'),('Secuenciador','64 pasos, ocho compases, 704 interrupciones y un ciclo de 14,08 segundos. La música se reproduce en bucle solo en el título.'),('Efectos','Láser propio, pulso enemigo, impacto metálico, explosión, alarma del jefe, power-up, victoria y GAME OVER. El motor AY utiliza los tres canales con prioridades y barridos; no bloquea la partida.'),('Muestra sonora','LEGIO_AETERNA_PREVIEW.wav acompaña al proyecto. Se trata de una síntesis aproximada de los registros reales AY, no de una grabación de Fuse. La ROM de carga puede emitir ruido de cinta.')]:y=block(y,t,s)
end()
head('Memoria técnica','Construcción y archivos','Código fuente reproducible · paquete de publicación.');y=H-148
for t,s in [('Compilación','Python 3 y Pillow: ejecutar build.py y make_tap.py desde la raíz. El ensamblador genera los bytes Z80 directamente. NumPy se utiliza en las pruebas; SciPy permite regenerar el banco de enemigos a partir de sus referencias.'),('TAP','125.554 bytes, 13 bloques, cargador de 248 bytes. Se comprueba cada checksum y la reconstrucción de los siete bancos completos y de los recursos del banco 5.'),('Recursos','assets/ contiene pantallas, sprites, máscaras, fuente, HUD y referencias. Los archivos bank0/1/3/4/6.bin y enemy_bank.bin incluyen datos preparados; symbols.json recoge las direcciones del ensamblador.'),('Material histórico','Algunos gráficos de prototipo se conservan como recursos de desarrollo, no como enemigos vigentes. El atlas muestra los definitivos. Los nombres de módulos internos 076/077 se mantienen para trazabilidad.'),('Edición 1.0','Se han cambiado los nombres de distribución y la documentación, no el código generado. El TAP reconstruido es idéntico byte a byte al de la V0.7.7 aprobada. El SNA se entrega exclusivamente para pruebas.')]:y=block(y,t,s)
end()
head('Memoria técnica','Validación final','Resultados de la nueva ejecución de las pruebas de regresión.');y=H-148
for t,s in [('1.700','Iteraciones con comparación exacta de pantallas, 340 desplazamientos preparados y cuatro familias enemigas.'),('583','Filas de tiles verificadas, 30 diccionarios, cinco bancos y ocho anclajes BASTION.'),('64','Casos del HUD en ambos bancos de pantalla; arte preservado.'),('479','Fotogramas del jefe comparados byte a byte; diez proyectiles simultáneos como máximo observado.'),('2.688','Casos de posición, fase y dirección de movimiento; límites comprobados.'),('704 × 2','Dos vueltas idénticas del tema AY; conservación de registros y silencio al empezar.'),('24 + 100','Interrupciones de explosión y recuperación; siete detonaciones finales de la nodriza.')]:
 text(M,y,t,18,'H',red);y=para(s,M+105,y+8,W-2*M-105,11.5,16)-23
rule(y+9);para('Alcance: intérprete de instrucciones Z80, no emulación de ULA ni ROM real de cinta. La aprobación jugable corresponde a la V0.7.7 y la identidad binaria está comprobada. Los registros completos se incluyen en PRUEBAS_V1_0.txt.',M,y-4,size=10.5,leading=15,color=grey);end()
head('Créditos','ALEA IACTA EST.','La suerte está echada.');figure(cap/'victoria.png',M,315,W-2*M,386,'Pantalla de victoria original · TARRACO VICTRIX.');text(M,267,'TONY C. WARE',22,'R');para('Diseño, dirección, código, arte y edición · 2026. Proyecto TARRACO para ZX Spectrum 128K. LEGIO AETERNA: tema original del proyecto. Historia, carátula y ficha industrial oficiales incluidas en la edición definitiva.',M,244,size=13,leading=19);text(M,113,'PASADO MILENARIO. GUERRA DEL FUTURO.',13,'B',red);end()
C.save();print(out,page,'páginas')
