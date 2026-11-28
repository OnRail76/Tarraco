# TARRACO — Master System edition

Port independiente del arcade vertical TARRACO para Sega Master System. Mantiene la identidad SOL-INVICTUS, ORBIS, FALX, TITAN, BASTION y la nodriza IMPERIUM; adapta el mapa a 256 × 192, paleta de 6 bits, patrones 4 bpp y sprites del VDP de Sega. La versión ZX Spectrum permanece intacta.

## Estado

Primera conversión jugable en desarrollo. La herramienta `tools/convert_assets.py` convierte el mapa original y los diseños aprobados a patrones y mapas de tiles compatibles con Master System. `src/main.c` contiene el nuevo motor: lectura de mando, scroll, formaciones, disparo, colisiones, jefe, HUD y sonido PSG. El código no reutiliza el renderizador de pantalla de Spectrum.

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

Cruceta: mover · 1: disparar · 2: activar potencia especial · START: comenzar/pausar.

