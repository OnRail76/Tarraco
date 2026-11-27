<div align="center">
  <img src="media/portada.jpg" alt="Carátula oficial TARRACO" width="480">

# TARRACO — ZX Spectrum 128K · V1.0

**PASADO MILENARIO. GUERRA DEL FUTURO.**

© 2026 Tony C. Ware

[Descargar juego TAP](proyecto/TARRACO_128_V1_0.tap) · [Manual y atlas PDF](proyecto/documentacion/TARRACO_V1_0_MANUAL_ATLAS.pdf) · [Releases](https://github.com/OnRail76/Tarraco/releases)
</div>

## Historia

1995. IMPERIUM ha despertado bajo las ruinas de Tarragona. La E.D.F. envía su interceptor SOL-INVICTUS para detener a los invasores metálicos que dominan el cielo de la Costa Daurada.

[Historia completa](proyecto/documentacion/HISTORIA.txt)

## Arcade vertical

- Mapa de Tarragona de 192 × 4664 píxeles, scroll vertical y defensas terrestres.
- ORBIS, FALX, TITAN y BASTION; nodriza con tres fases de combate.
- Disparo múltiple, mejoras de armamento y recorrido arcade en bucle.
- LEGIO AETERNA en el título y efectos de sonido AY durante la partida.

| Partida | Nodriza |
| --- | --- |
| ![Captura real de partida](media/partida.png) | ![Captura real del jefe, estado de prueba](media/nodriza.png) |

## Jugar

Abrir el TAP en Fuse, seleccionar ZX Spectrum 128K y cargar la cinta con `LOAD ""` si no arranca automáticamente. Pulsar SPACE/FIRE después de la carga y en el título.

| Acción | Control |
| --- | --- |
| Arriba / abajo | Q / A |
| Izquierda / derecha | O / P |
| Fuego | SPACE |
| Joystick | Kempston |
| Velocidad del scroll | 1 / 2 / 3 |

## Proyecto completo

| Contenido | Ruta |
| --- | --- |
| Código, compilación y pruebas | [proyecto/](proyecto/) |
| Arte oficial ultra HD | [arte_oficial/](proyecto/arte_oficial/) |
| Manual, atlas e historia | [documentacion/](proyecto/documentacion/) |
| Capturas PNG y SCR | [capturas/](proyecto/capturas/) |
| Recursos gráficos | [assets/](proyecto/assets/) |
| Ocho bancos de RAM | [bancos_ram/](proyecto/bancos_ram/) |
| Tema principal | [LEGIO AETERNA (WAV)](proyecto/LEGIO_AETERNA_PREVIEW.wav) |

La muestra WAV es una aproximación de los registros AY, no una grabación de Fuse. Las pruebas automatizadas ejecutan instrucciones Z80, sin emular la contención ULA ni la carga ROM. La V1.0 conserva el TAP aprobado byte a byte.

[Instrucciones de compilación](proyecto/README.md#construcción) · [Manifiesto SHA-256](proyecto/SHA256SUMS.txt)

**SHA-256 del TAP:** `3660c888812095b1986d93acf59f28ff61b3fb633b6083830079ef670f2c7fc8`

La licencia MIT preexistente del repositorio se conserva sin modificaciones. Créditos creativos del juego: Tony C. Ware.

**TARRACO VICTRIX.**
