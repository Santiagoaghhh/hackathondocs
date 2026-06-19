# MetroEye

Demo para el Reto 2: Reinventando la Experiencia Metrolinea.

MetroEye simula un agente visual-operativo para estaciones de transporte:

1. Cuenta personas esperando en una estacion.
2. Calcula ocupacion contra capacidad de la ruta.
3. Un agente decide la accion operativa.
4. Muestra dashboard, alerta al centro de control y mensaje al usuario.

## Demo rapida en Windows

Abre PowerShell o CMD y entra a la carpeta del proyecto:

```powershell
cd C:\Users\Usuario\Downloads\HACKATHON
```

La forma mas simple es ejecutar el launcher `.bat`:

```powershell
.\run_demo.bat
```

Si prefieres PowerShell, Windows puede bloquear scripts `.ps1` por politica de ejecucion. Usa:

```powershell
powershell -ExecutionPolicy Bypass -File .\run_demo.ps1
```

Tambien puedes ejecutar directamente el Python incluido por Codex:

```powershell
& "C:\Users\Usuario\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" "C:\Users\Usuario\Downloads\HACKATHON\main.py" --demo --delay 0
```

Si tienes Python instalado y disponible en PATH:

```powershell
python main.py --demo
```

## Escenarios del pitch

- Normal: ocupacion estable, solo monitoreo.
- Warning: ocupacion cerca del limite, recomienda ruta alternativa.
- Critical: sobrecupo, despacha bus auxiliar.

## Ejecutar con imagen

Primero entra a la carpeta del proyecto:

```powershell
cd C:\Users\Usuario\Downloads\HACKATHON
```

Luego ejecuta:

```powershell
python main.py --image data/samples/stop_01.jpg --route P10
```

Para forzar un conteo y no depender de vision:

```powershell
python main.py --image data/samples/stop_01.jpg --route T5 --count 61
```

Con el Python incluido por Codex, usa rutas completas:

```powershell
& "C:\Users\Usuario\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" "C:\Users\Usuario\Downloads\HACKATHON\main.py" --image "C:\Users\Usuario\Downloads\HACKATHON\data\samples\stop_01.jpg" --route T5 --count 61
```

## Dependencias

La demo base no requiere APIs. Si instalas dependencias opcionales, puede usar:

- Moondream para conteo visual.
- Gemini / Google Generative AI para decision del agente.
- FiftyOne para visualizacion de datasets anotados.
- Twilio para SMS real.

Sin esas dependencias, el sistema usa fallbacks deterministas para que el pitch no se rompa.

Para instalar solo dependencias livianas:

```powershell
pip install -r requirements-minimal.txt
```

Para instalar todas las dependencias propuestas originalmente:

```powershell
pip install -r requirements.txt
```

Nota: `fiftyone`, `moondream` y librerias de IA pueden tardar bastante o requerir configuracion adicional. No son necesarias para correr la demo base.

## Plugin local de FiftyOne

El proyecto incluye un plugin local de FiftyOne en:

```text
plugins\metroeye_occupancy
```

El plugin agrega el operador:

```text
@metroeye/occupancy/analyze_occupancy
```

Ese operador procesa las muestras de un dataset de FiftyOne y escribe campos como:

- `metroeye_occupancy_pct`
- `metroeye_status`
- `metroeye_action`
- `metroeye_urgency`
- `metroeye_user_message`

### Instalar dependencias de FiftyOne

```powershell
cd C:\Users\Usuario\Downloads\HACKATHON
pip install -r requirements-fiftyone.txt
```

Si estas usando el Python incluido por Codex:

```powershell
& "C:\Users\Usuario\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m pip install -r "C:\Users\Usuario\Downloads\HACKATHON\requirements-fiftyone.txt"
```

### Instalar el plugin en FiftyOne

```powershell
cd C:\Users\Usuario\Downloads\HACKATHON
python install_fiftyone_plugin.py
```

Con Python de Codex:

```powershell
& "C:\Users\Usuario\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" "C:\Users\Usuario\Downloads\HACKATHON\install_fiftyone_plugin.py"
```

### Crear dataset de demo para el plugin

```powershell
python fiftyone_demo.py
```

Con Python de Codex:

```powershell
& "C:\Users\Usuario\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" "C:\Users\Usuario\Downloads\HACKATHON\fiftyone_demo.py"
```

### Abrir FiftyOne y correr el operador

```powershell
.\run_fiftyone_app.bat
```

En la app de FiftyOne:

1. Abre el operador `@metroeye/occupancy/analyze_occupancy`.
2. Usa `person_count` como campo de conteo.
3. Elige la ruta, por ejemplo `P10`, `RD15` o `T5`.
4. Ejecuta el operador y revisa los campos `metroeye_*` en las muestras.

## Pitch de 3 minutos

1. "MetroEye detecta sobreocupacion en estaciones de Metrolinea usando vision artificial."
2. "Cuando la capacidad supera el umbral, el agente razona con contexto de ruta y capacidad."
3. "El centro de control recibe una accion operativa concreta."
4. "El usuario recibe una recomendacion simple: esperar menos, tomar alternativa o saber que viene un bus auxiliar."
5. "El valor es reducir congestiones visibles antes de que se vuelvan una mala experiencia de servicio."
