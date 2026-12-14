# gpu-cost-optimizer — AGENTS.md

> Repositorio del ecosistema belentani7. Adaptado automáticamente con superpowers + impeccable.

## Contexto del proyecto

Repositorio clonado de GitHub (belentani7/gpu-cost-optimizer). Tecnología detectada: python, has-security-md.

## Reglas de desarrollo

### Protocolo spec-first

Toda modificación sigue: PRD → SRS → Design Doc → ADR → Plan → Tests GWT.

### Impeccable (diseño frontend)

Registro brand y product. Pre-ship checklist obligatoria:
- Body text contrast >= 4.5:1
- No muted gray on tinted backgrounds
- Line length capped at 65-75ch
- Display letter-spacing >= -0.04em
- No gradient text
- No side-stripe borders
- No eyebrow on every section
- No identical card grids
- No nested cards
- z-index semántico, nunca 999/9999
- Animaciones con prefers-reduced-motion
- No bounce ni elastic easing
- Touch targets >= 44px
- Estados vacío, error y carga diseñados

### Tokens de diseño (CANON)

- Negro vacío: #05030a
- Rojo neón: #ff073a
- Dorado Zion: #d4af37
- Cyan señal: #4de8e0

## Seguridad

- No commitear secretos, API keys, tokens ni credenciales.
- Ejecutar gitleaks antes de cada push.
- CODEOWNERS: @belentani7 revisión requerida.

## Comandos

- Despliegue: copiar archivos (cero build) salvo que el repo tenga package.json o equivalent.

## Convenciones de commit

`type(scope): summary` (feat, fix, docs, chore, refactor, test, perf, style).

<!-- repo-forge:agents:inicio -->
# AGENTS.md — instrucciones para agentes

Cualquier agente que toque **GPU Cost Optimizer** debe:

1. Leer `BIBLIA.md` y `plataforma/FICHA.md` antes de escribir.
2. Ejecutar `python scripts/doctor.py` al empezar y al terminar.
3. Respetar el techo de alcance: no añadir módulos que la ficha no describa.
4. No borrar archivos, no reescribir historia, no hacer push sin pedido explícito.
5. Declarar en el informe qué se ejecutó y qué no; lo no ejecutado no se afirma.

## Comandos seguros

| Comando | Efecto |
|---|---|
| `python scripts/doctor.py` | Solo lectura; devuelve el estado de reglas |
| `python -m unittest discover -s tests` | Pruebas locales |

<!-- repo-forge:agents -->
<!-- repo-forge:agents:fin -->


---

## Stack GK aplicado (gk.txt) — especificación complementaria

Este repositorio sigue el dossier `C:\Users\USER\Desktop\gk.txt` (Python 3.15 + WebGL/WebGPU + MCP + bases de datos + big data de sonido). Resumen normativo:

### Frontend / WebGL
- TypeScript / ES Modules; Three.js r187+ con WebGPURenderer -> fallback WebGL2.
- Shaders GLSL ES 3.00 / WGSL (TSL). Texturas KTX2 (Basis Universal); geometría GLB (glTF 2.0/2.1) + Meshopt/Draco.
- Presupuestos UHD 620: <100-150k triángulos visibles, <100 draw calls, KTX2 <=2048^2.

### Backend / Python
- Python 3.12+ (objetivo 3.15: lazy imports, UTF-8 por defecto, free-threading opcional); uv gestiona dependencias.
- FastAPI/Starlette + Pydantic v2 en APIs; validación en frontera.

### Agentes / MCP
- MCP Python SDK v2.3.0 (MCPServer, mcp-types, OpenTelemetry); protocolo MCP 2026-07-28 stateless.
- Transportes stdio (local) y Streamable HTTP (remoto con auth).

### Datos / Big Data
- SQLite (.db, WAL) para estado/OLTP; DuckDB (.duckdb) para analítica; PostgreSQL+pgvector en producción.
- LanceDB/Qdrant para embeddings (CLAP 512d); Parquet (Zstd) y Arrow IPC zero-copy para intercambio columnar.
- WebDataset (.tar shards) para datasets multimedia masivos.

### Audio / DSP
- Web Audio API + AudioWorklet (128 muestras @48 kHz); PannerNode HRTF.
- Salida web: Opus 96 kbps (~0.7-1.4 MiB/min); archivo: FLAC (-8) desde WAV/BWF 44.1/48 kHz 24-bit.
- Loudness: loudnorm I=-14 LUFS, TP=-1.5 dBTP (Spotify). Fórmula: bytes=sr*ch*(bits/8)*seg.
- Python: librosa, soundfile, pyloudnorm, ffmpeg; features mel/MFCC/CLAP.

### Seguridad
- Nunca commitear .env, *.pem, id_rsa*; gitleaks obligatorio (ver hygiene.yml / .gitleaks.toml).
- Secrets solo en variables de entorno de usuario (Windows); citar nombre + últimos 4 chars.
