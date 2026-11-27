# TARRACO — ZX Spectrum 128K · V1.0

**Pasado milenario. Guerra del futuro.**

© 2026 Tony C. Ware. Edición definitiva del arcade vertical TARRACO.

## Jugar
- Abrir `TARRACO_128_V1_0.tap` en Fuse, modelo ZX Spectrum 128K. Arrancar la cinta con LOAD "" si no se inicia automáticamente. Pulsar SPACE/FIRE tras la carga y en el título.
- Q arriba, A abajo, O izquierda, P derecha, SPACE fuego; joystick Kempston (detección integrada). Teclas 1/2/3: velocidad del scroll (rápida/normal/lenta).
- Tres vidas iniciales, disparo continuo, cuatro proyectiles básicos simultáneos. Recoger mejoras para disparo doble y triple.
- Destruir las cuatro torretas laterales de la nodriza para abrir el núcleo. Tras TARRACO VICTRIX comienza otra vuelta.
- Truco de prueba: ABAJO, ABAJO, FUEGO en el título (invulnerabilidad, confirmación AY).

## Edición
La V1.0 es la promoción de la V0.7.7 aprobada. TAP y SNA reconstruidos, idénticos byte a byte a los originales. No se ha modificado la jugabilidad. El TAP es la distribución principal; el SNA se conserva únicamente como salida técnica para reproducir las pruebas.

## Construcción
Python 3 con Pillow; NumPy para las pruebas. SciPy solo para regenerar el banco de enemigos desde sus referencias. Ejecutar desde esta carpeta:

```sh
python build.py
python make_tap.py
python test128.py
python test_hud.py
python test_arcade.py
python test_boss076.py
python test_music077.py
```

`build.py` ensambla directamente el código Z80 y genera el SNA, `make_tap.py` genera el cargador y comprueba la reconstrucción bancaria. Los nombres internos de los módulos 076/077 se preservan para trazabilidad. `capturar.py` exporta pantallas nativas de la prueba Z80 (el jefe usa estados de prueba preparados). `make_map.py` y `new_enemies.py` son herramientas auxiliares; no son necesarias para compilar desde los bancos ya entregados. Los recursos de prototipo heredados bajo `assets/ENEMIGOS` y `assets/LEGIONARIO` se conservan como material de desarrollo; los gráficos definitivos de enemigos son ORBIS, FALX, TITAN y BASTION. No se ha asignado una licencia de redistribución sin autorización del autor.

## Contenido
- `documentacion/TARRACO_V1_0_MANUAL_ATLAS.pdf`: historia, manual, atlas de gráficos reales y memoria técnica.
- `arte_oficial/`: carátula y ficha industrial PNG ultra HD originales.
- `capturas/`: PNG y SCR nativos.
- `assets/`, `bank*.bin`, `enemy_bank.bin`, `enemy_ptr.bin`, `fixed.bin`, `lower.bin`: fuentes gráficas y bancos compilados.
- `LEGIO_AETERNA_PREVIEW.wav`: aproximación sonora de la secuencia AY, no grabación de Fuse.
- `documentacion/PRUEBAS_V1_0.txt`: nueva ejecución de las pruebas de regresión.

La validación automatizada ejecuta instrucciones Z80 con un intérprete, no una emulación de la ULA ni de la ROM de cinta. La aprobación jugable corresponde a la V0.7.7; la identidad binaria garantiza que esta promoción no altera el ejecutable. No se afirma una tasa de fotogramas real medida.

`bancos_ram/` contiene los ocho bancos de 16 KiB exportados de la instantánea inicial. El PDF se puede regenerar con `python documentacion/generar_atlas.py` (ReportLab, Pillow, fuentes Lato y DejaVu Serif instaladas en las rutas indicadas en el script). La carátula y la ficha industrial utilizan páginas de proporción original para evitar cualquier recorte. El PNG ultra HD de cada ilustración se conserva íntegro.
