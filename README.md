# GPU Cost Optimizer

**Modelar antes de gastar.** Herramienta de estimación de costes y optimización de workflows de difusión. Compara tiempos simulados, resoluciones, pasos del scheduler y límites de VRAM sin consumir GPU.

> **Transparencia:** este proyecto calcula estimaciones heurísticas; **no ejecuta ni cronometra GPUs reales**, no garantiza ahorros ni calidad visual, y no consulta tarifas actuales automáticamente. Los porcentajes sugeridos son hipótesis para comprobar con benchmarks reales. Los precios integrados son referencias históricas de 2024–2025, **no presupuestos vigentes en 2026**.

## Instalación reproducible

Python 3.9 o superior. Desde el repositorio existente:

```bash
git clone https://github.com/belentani7/gpu-cost-optimizer.git
cd gpu-cost-optimizer
python -m pip install -e ".[dev]"
gpuopt --help
gpuopt list-gpus
```

No se asume que este paquete esté publicado en PyPI.

## Calculadora web offline

Abre [`docs/index.html`](docs/index.html) en un navegador moderno para importar un workflow JSON, ajustar sus valores, comparar las siete GPU incluidas y descargar el workflow o la estimación. La aplicación es estática: no necesita cuenta, servidor, GPU, credenciales ni conexión de red. El guardado local está desactivado hasta que marques **Remember this draft on this device**.

Los tiempos y la VRAM son heurísticas simuladas. Las tarifas son referencias históricas de 2024-2025 y no cotizaciones actuales. Revisa los precios del proveedor y mide tu workflow antes de usar estas cifras para presupuestar.

La web también publica una **propuesta** de servicios opcionales (soporte, despliegue gestionado y consultoría). El núcleo sigue siendo gratuito y no hay checkout integrado; las condiciones de cada servicio se acuerdan por separado.

## Uso completo

Se entrega un archivo de ejemplo funcional en [`examples/workflow.json`](examples/workflow.json). No es necesario inventar un JSON antes de usar la aplicación.

```bash
# Perfil estimado de coste / latencia
gpuopt profile examples/workflow.json --gpu a100

# Propuesta de configuración ajustada al objetivo
gpuopt optimize examples/workflow.json --target-cost 0.50 --gpu a100

# Comparación heurística de GPU
gpuopt compare examples/workflow.json --gpus a100,h100,l40s

# Informe Markdown con plan y escenarios
gpuopt report examples/workflow.json --gpu a100 --output optimization-report.md

# Informe JSON legible por máquina (etiquetado como simulación)
gpuopt report examples/workflow.json --gpu a100 --format json --output report.json

# Tarifas de REFERENCIA HISTÓRICA, no tarifas de compra actuales
gpuopt list-gpus
```

## Presupuesto facturable con tarifa actual (nueva función)

El nuevo comando **budget** responde a una pregunta distinta del simulador: cuánto podrías pagar si cada ejecución tuviera tiempo de arranque, mínimos de facturación y redondeo del proveedor. Para evitar compras basadas en tarifas históricas, la tarifa por GPU/hora es **obligatoria** y la introduces tú, tras confirmarla con el proveedor.

```bash
gpuopt budget examples/workflow.json --gpu a100 --usd-per-hour 2.75 --jobs 100 \
  --startup-seconds 40 --minimum-billable-seconds 60 --billing-quantum-seconds 60

# Salida JSON para presupuesto, dashboard o auditoría (sin enviar datos a ninguna API)
gpuopt budget examples/workflow.json --gpu h100 --usd-per-hour 4.00 \
  --jobs 200 --startup-seconds 25 --format json > presupuesto.json
```

Muestra costes separados de cálculo base y factura estimada, sobrecoste de arranque/mínimos/redondeos, comprobación **heurística** de VRAM, condiciones y exclusiones. El redondeo se calcula **por trabajo**, no sobre la suma de trabajos. Si se contrata un servidor encendido y se comparten arranques entre tareas, hay que modelar ese otro contrato con supuestos distintos.

**Limitaciones explícitas:** la duración y la VRAM siguen siendo predicciones offline; no se miden dispositivos reales. La tarifa es un dato que introduce el operador, no una consulta en vivo. Impuestos, almacenamiento, salidas de datos, APIs, cola, volúmenes reservados o descuentos no están incluidos. No compres recursos sin comprobar compatibilidad, precio vigente y calidad del resultado con el proveedor.

## Contrato JSON

```json
{
  "name": "character_generation",
  "pipeline": "stable-diffusion",
  "model": "sd-xl-base",
  "scheduler": {"type": "euler_a", "steps": 50},
  "resolution": [1024, 1024],
  "batch_size": 1,
  "guidance_scale": 7.5,
  "safety_checker": true,
  "vae_tiling": false
}
```

## Qué incluye

- `optimizer/profiler.py`: modelo de duración **simulada** por etapa y GPU.
- `optimizer/analyzer.py`: cuellos de botella y alternativas con ahorro **estimado**.
- `optimizer/strategies.py`: transformaciones del workflow, sin renderizar ni alterar originales.
- `optimizer/recommender.py`: recomendaciones heurísticas y comparación de GPUs.
- `optimizer/pricing.py`: tabla de precios históricos de referencia y funciones para estimar coste.
- `optimizer/report.py`: resumen y exportación Markdown/JSON.
- `optimizer/cli.py`: entrada `gpuopt` y seis comandos reales.
- `docs/index.html`: página de producto estática existente.

Los ahorros pueden ser negativos, nulos o distintos a los estimados. Comprueba rendimiento, compatibilidad de modelo y calidad visual en el proveedor elegido antes de cambiar un workload productivo. Para costes reales, sustituye las tarifas históricas por precios actuales del proveedor y considera descuentos, almacenamiento, tráfico y tiempo de arranque.

## Calidad y publicación

```bash
python -m compileall -q optimizer tests
python -m pytest -q
gpuopt --help
gpuopt list-gpus
gpuopt profile examples/workflow.json --gpu a100
```

No aprobar una publicación si CI no llega a ejecutar los pasos o si falla cualquier prueba. El paquete no necesita secretos ni acceso a servicios externos para la demostración offline.

## Licencia

Licencia propietaria: consulta LICENSE.

<!-- repo-forge:readme:inicio -->
## Qué es

**GPU Cost Optimizer** — herramienta de coste de GPU.

Una herramienta que se puede auditar: dice qué hace, lo hace, y deja rastro de lo que hizo.

## Estado medido

| Dato | Valor |
|---|---|
| Lenguajes | HTML, Python, Markdown, CSS, JavaScript, JSON |
| Archivos / líneas | 234 / 10893 |
| Páginas HTML | 16 |
| Tests detectados | 112 Python (pytest) + 11 web (node --test) |
| Cumplimiento de reglas | 47/47 (100.0%) |

Todo lo anterior se midió en disco el 2026-11-25; no es una estimación.

## Uso

```bash
python -m pytest -q
node --test tests/web-*.test.cjs
python scripts/doctor.py
```

## Estructura

```
assets/
brand/
data/
docs/
examples/
magic/
optimizer/
plataforma/
producto/
scripts/
```

## Diseño de plataforma

- Simulador
- Comparativa
- Límites de VRAM
- Informe

La ficha completa —máximo potencial, marca, fases de monetización y recursos— vive en
[`plataforma/FICHA.md`](plataforma/FICHA.md). Los tokens de marca están en
[`brand/tokens.css`](brand/tokens.css).

## Reglas del proyecto

Este repositorio sigue el catálogo oficial del ecosistema (`GH-*`, `WEB-*`, `ACC-*`,
`SEO-*`, `COH-*`, `DEV-*`). El gate se ejecuta con:

```bash
python scripts/doctor.py
```

## Licencia

MIT. Ver [`LICENSE`](LICENSE).
<!-- repo-forge:readme:fin -->

## Producto

Oferta, precio y cobro: [`producto/OFERTA.md`](producto/OFERTA.md) · [`producto/precios.json`](producto/precios.json) · [`producto/landing.html`](producto/landing.html)

## Verificacion

```bash
python -m pytest -q
```


## 🌌 Módulo Integrado BELENTANI MAX+ (Tutor IA, Voz Humana y Terminal Win)
- **Tutor IA Adaptativo**: Asistencia pedagógica y técnica integrada.
- **Voz Humana de Artista**: Síntesis de voz con perfil Belentani (andrógino sutil, close-mic, -14 LUFS).
- **Terminal Windows 11 Simulada**: Interfaz de comandos interactiva integrada.
