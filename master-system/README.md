# TARRACO — Master System edition

Port independiente del arcade vertical TARRACO para Sega Master System. Mantiene la identidad SOL-INVICTUS, ORBIS, FALX, TITAN, BASTION y la nodriza IMPERIUM; adapta el mapa a 256 × 192, paleta de 6 bits, patrones 4 bpp y sprites del VDP de Sega. La versión ZX Spectrum permanece intacta.

## Estado

Port en desarrollo. La conversión trabaja a 256 × 192, con fondos por tiles a color en zonas azul/cian y ocaso dorado, sprites SMS con transparencia, scroll vertical por VDP, patrones de oleadas, disparo mantenido, arma múltiple temporal, jefe, HUD y melodía de tres canales PSG. El renderizador ZX no se reutiliza.

La ROM se sella y valida con la cabecera estándar `TMR SEGA` antes de entregarse. La versión anterior no incluía esa firma y ciertos emuladores no la reconocían; esta build corrige ese fallo. Falta validar visualmente la ejecución en un emulador o consola Master System.

## Compilar

Requiere SDCC, Python 3 con Pillow, NumPy y SciPy, y [devkitSMS](https://github.com/sverx/devkitSMS). Desde este directorio:

```sh
make DEVKITSMS=/ruta/a/devkitSMS
```

El resultado es `build/TARRACO_MS.sms`, compatible con hardware NTSC/PAL y emuladores de Master System. La compilación regenera los tiles Sega a partir de los gráficos del proyecto ZX. Para regenerarlos manualmente:

```sh
python3 tools/convert_assets.py --project ../proyecto --out src
```

Los recursos originales conservan sus créditos y licencias. El código fuente de esta adaptación sigue la licencia MIT del repositorio.

## Controles

Cruceta: mover · 1: comenzar y mantener para disparar · 2: activar el arma múltiple durante ocho segundos.

