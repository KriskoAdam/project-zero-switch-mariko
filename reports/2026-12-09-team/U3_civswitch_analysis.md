> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial issuer-only; DHCP lp2p only; NFC 0x57160 destructor, roots 0x534e4/0x53584/0x531dc; OOM callback set; cert callback every mode; value 7=shareddata:/ prefix.

> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial issuer-only; DHCP lp2p only; NFC 0x57160 destructor, roots 0x534e4/0x53584/0x531dc; OOM callback set; cert callback every mode; value 7=shareddata:/ prefix.

# U3 — Análisis de la documentación pública de CivSwitch

**Fecha de revisión:** 9 de diciembre de 2026  
**Tarea:** U3 — CivSwitch Documentation Analysis  
**Entregable:** `U3_civswitch_analysis.md`  
**Repositorio revisado:** `Gezine/CivSwitch`, rama `main`, commit `f6b0f2bd285e7b32c0a1968181046f18edd79708` (autor/committer: 14 de noviembre de 2026).  
**Release visible:** `1.0`, tag `bfb0ffa`, con actualización v3 fechada el 14 de noviembre de 2026.  
**Resultado:** se documenta una cadena de ejecución de código en espacio de usuario asociada al juego Civilization VII; no se verificó en una consola en esta revisión.  
**Relevancia para Project Zero:** es contexto público de una vía de ejecución dentro del entorno del juego; por sí solo no demuestra una vulnerabilidad en Horizon, un escape del sandbox, privilegios de sistema ni jailbreak para Switch V2/Mariko.

## Resumen ejecutivo

CivSwitch se presenta como una herramienta de XSS para la edición de Switch 1 de Civilization VII, limitada por su README a la versión 1.0.0 del juego en cartucho físico. El repositorio organiza el trabajo en dos componentes: **PicoSwitch**, firmware para una placa Raspberry Pi Pico que actúa como macro de mando/teclado USB, y **installer-creator**, que prepara un disparador persistente en los datos de guardado del juego a partir de un payload JavaScript. El proyecto describe además un cargador remoto de JavaScript y un script para enviar payloads a ese cargador. Estos son flujos documentados por el mantenedor; esta revisión no los ejecutó.

El README afirma que deberían funcionar firmwares Switch 1/2 desde 20.x.x hasta 23.0.1, pero solo enumera pruebas del autor en Switch 1 con 22.5.0 y Switch 2 con 20.4.0 y 23.0.1. Esas afirmaciones no identifican una Switch V2/Mariko concreta ni aportan registros reproducibles. Por eso, la compatibilidad específica con el objetivo declarado como Mariko/HOS 23.0.1 queda **UNKNOWN**; la afirmación general del README queda **DOCUMENTED BUT UNTESTED** por esta revisión.

## Alcance, método y revisión de fuentes

- Revisé visualmente las páginas 6–7 del PDF de tareas local para confirmar el prompt U3 y los estados exigidos.
- Consulté el README principal, los README de PicoSwitch e installer-creator, el commit de `main` y la página de releases del repositorio upstream de GitHub. Las URLs y la revisión exacta constan en el registro CSV incluido en el paquete.
- Comprobé las rutas locales registradas: `D:\Adam reports\U3_Último_Research`, el árbol `D:\Adam reports\switch\switch\Collected`, `D:\project-zero-switch-mariko-main` y `D:\informes`. Al revisar el destino antes de guardar los informes, solo estaban las imágenes temporales renderizadas del PDF para esta inspección; no se observó un informe o ZIP U3 previo. En las áreas de documentación, reportes y repositorio local de `switch` no apareció una copia identificable de CivSwitch; los archivos ZIP de `Collected\03_Archives` no tenían entradas con nombres CivSwitch/Civilization. No afirmo que se haya inspeccionado el contenido de cada archivo comprimido ajeno a CivSwitch.
- No cloné, compilé ni ejecuté el payload; no modifiqué archivos de `switch`, el repositorio de Project Zero ni el repositorio upstream. No hice prueba en consola, no cambié partidas ni conecté equipos.

## Propósito y arquitectura documentados

El README describe CivSwitch como una cadena de entrega de JavaScript usando una XSS en el chat del juego. En términos de arquitectura, sin reconstruir pasos operativos:

1. **PicoSwitch:** el código del repositorio compone un macro USB de teclado/mando para introducir el payload previsto en la interfaz del juego. Se publican variantes para RP2040 y RP2350, además de distribuciones de teclado US/JIS.
2. **Payload compartido y cargador:** `core.js` es el payload común que usan los componentes. El README de PicoSwitch describe la preparación del JavaScript para el contexto del chat y un cargador remoto para recibir JavaScript desde un ordenador.
3. **Persistencia en datos del juego:** `installer-creator` toma un payload JavaScript y una plantilla de guardado para escribir un disparador en los datos de Civilization VII, de modo que el payload configurado vuelva a ejecutarse al cargar la partida, según el proyecto.
4. **Herramienta de envío:** `send_js.py` aparece como cliente para transmitir un archivo JavaScript al cargador y recoger su salida. No se usó ni se verificó.

Esta descripción es deliberadamente arquitectónica; no incluye código de payload, comandos, pasos de instalación ni secuencias de interacción que activarían la técnica.

## Matriz de funciones y evidencia

| Capacidad o afirmación | Estado | Evidencia y límites | Relevancia para Mariko/HOS 23.0.1 |
|---|---|---|---|
| Propósito de CivSwitch como XSS/userland para la edición Switch 1 de Civilization VII | **DOCUMENTED** | README upstream; no se reprodujo el comportamiento. | No es una afirmación de vulnerabilidad de Horizon ni de jailbreak a nivel de sistema. |
| Requisito del juego Civilization VII 1.0.0 en cartucho físico | **DOCUMENTED** | Restricción explícita del README; no se probó otra versión o formato. | La tarea debe distinguir la versión/edición del juego de la versión del firmware. |
| Macro USB PicoSwitch en RP2040/RP2350 y variantes de layout | **DOCUMENTED** | README y release; hardware no inspeccionado ni probado. | No demuestra soporte para una revisión de consola específica. |
| Entrega de JavaScript por un cargador remoto | **DOCUMENTED BUT UNTESTED** | Descrita por el README y arquitectura de componentes; no se estableció el límite efectivo de permisos ni se observó ejecución. | Compatibilidad y permisos reales en la consola objetivo son **UNKNOWN**. |
| Disparador persistente basado en guardado del juego | **DOCUMENTED BUT UNTESTED** | installer-creator describe modificación de la partida y ejecución posterior al cargarla. No se evaluó fiabilidad, rollback ni integridad de los datos. | No equivale a persistencia del sistema Horizon ni a instalación de software del sistema. |
| Compatibilidad general Switch 1/2, firmware 20.x.x–23.0.1 | **DOCUMENTED BUT UNTESTED** | Afirmación “should work” del README; no es una matriz de compatibilidad independiente. | No se debe presentar como prueba para Switch V2/Mariko. |
| Pruebas que el README atribuye al autor: Switch 1 22.5.0; Switch 2 20.4.0 y 23.0.1 | **DOCUMENTED BUT UNTESTED** | Versiones listadas sin modelo exacto, logs, procedimiento reproducible ni corroboración independiente en esta revisión. | No confirma Mariko/HOS 23.0.1. |
| Compatibilidad específica con Switch V2/Mariko | **UNKNOWN** | No se encontró una identificación explícita de Mariko/T210B01 ni un registro de prueba por revisión de hardware en los documentos upstream consultados. | Debe permanecer desconocida hasta obtener evidencia específica. |
| Escape de sandbox, ejecución en kernel, privilegio de sistema, BootROM o jailbreak | **UNKNOWN / NOT DEMONSTRATED** | Los documentos examinados describen XSS/userland y no presentan una demostración de esos límites superados. | No afirmar que CivSwitch sea un jailbreak de sistema para Mariko. |
| Ausencia de funciones adicionales no documentadas | **UNKNOWN** | La revisión de documentación no prueba que una función no exista en el código o en otros componentes. | No inferir ausencia ni compatibilidad por analogía. |

**DEMONSTRATED:** esta revisión no asigna ese estado a ninguna capacidad en hardware; no hubo ejecución independiente. La existencia de los documentos y del commit público sí quedó observada, pero no es una demostración de comportamiento en consola.

## Entradas, salidas, dependencias y requisitos

- **Entradas que el proyecto documenta:** un payload JavaScript; la versión compatible de Civilization VII en cartucho; una placa Pico compatible y un ordenador anfitrión; para la fase de persistencia, una partida/plantilla de guardado y conectividad local entre el anfitrión y el cargador.
- **Salidas que el proyecto documenta:** firmware UF2 para la placa y layout seleccionados, un cargador que acepta JavaScript y un archivo de guardado modificado con un disparador persistente. No se generaron ni se incluyeron esos artefactos en este paquete.
- **Dependencias de construcción documentadas:** Pico SDK 2.3.1, toolchain ARM, CMake, Ninja, Node.js/npm con terser, Python y un compilador anfitrión moderno. Los requisitos exactos pueden variar según sistema operativo y variante de placa.
- **Efecto lateral declarado:** la documentación del instalador advierte que cambia datos de guardado y elimina archivos de guardado existentes del ámbito afectado antes de escribir el disparador. La seguridad del procedimiento, la reversibilidad y la conservación de partidas no se probaron aquí.
- **Requisitos de red/servicio:** la arquitectura documenta comunicación entre el ordenador anfitrión y el cargador. La revisión no verificó tráfico, límites de autenticación ni exposición fuera del entorno local.

## Soporte publicado frente a compatibilidad demostrada

El README mezcla una afirmación amplia (“should work”) con tres combinaciones que el autor dice haber probado. Para esta evaluación se separan así:

- **Documentado:** el proyecto declara el rango general de firmwares y enumera esos tres casos probados.
- **No verificado independientemente:** no se aportaron registros/testigos examinados por esta revisión para reproducirlos.
- **Desconocido:** si la prueba de Switch 1 se realizó en hardware Mariko; si el entorno del usuario coincide con el juego, región, cartucho, layout y revisión del código descritos; y si la ruta funciona de forma fiable en ese caso.

Que el README mencione Switch 2 con 23.0.1 no demuestra automáticamente compatibilidad de una Switch 1 V2/Mariko con el mismo firmware. Son categorías de hardware distintas en el propio texto y no se especifica qué modelo exacto se probó.

## Límites y relación con la investigación Project Zero

CivSwitch es relevante como material público para estudiar una ruta de ejecución de JavaScript asociada a una aplicación/juego y un flujo de carga de payload en userland. Puede orientar preguntas documentales sobre el proceso anfitrión, manejo de datos del juego, límites del contexto JavaScript y permisos efectivos. No es evidencia de un defecto de BrowserDll, de un fallo en el kernel Horizon, ni de que una condición observada en otros artefactos del proyecto sea alcanzable desde CivSwitch.

La documentación consultada no demuestra escape de sandbox, acceso al kernel, privilegios elevados, escritura arbitraria fuera del ámbito documentado de guardado, persistencia de sistema, ni ejecución en el entorno de la consola declarada como Mariko. Tampoco es una prueba de jailbreak. No se detectó una contradicción de versión dentro del README principal; sí hay una brecha de precisión entre el amplio “should work” y la lista limitada de plataformas/firmwares que el autor declara haber probado.

## Conclusión

**CivSwitch está DOCUMENTED como una herramienta pública de XSS/userland ligada a Civilization VII, con componentes PicoSwitch, cargador JavaScript e instalador de disparador en datos del juego.** Las funciones descritas y la lista de compatibilidad son afirmaciones de los mantenedores, no resultados reproducidos por esta revisión. La compatibilidad específica con Switch V2/Mariko en HOS 23.0.1 permanece **UNKNOWN**. No hay en las fuentes examinadas demostración de escape de sandbox ni de jailbreak de sistema.

**Veredicto Project Zero:** **NO VULNERABILITY CONFIRMED. NO JAILBREAK DEMONSTRATED.**

## Fuentes públicas y revisión exacta

1. [Repositorio CivSwitch — Gezine/CivSwitch](https://github.com/Gezine/CivSwitch/tree/f6b0f2bd285e7b32c0a1968181046f18edd79708) — `main` en commit `f6b0f2bd285e7b32c0a1968181046f18edd79708`, fechado 2026-11-14; consultado 2026-12-09.
2. [README principal, permalink al commit revisado](https://github.com/Gezine/CivSwitch/blob/f6b0f2bd285e7b32c0a1968181046f18edd79708/README.md) — propósito, versión de juego, compatibilidad declarada, pruebas atribuidas y componentes.
3. [README de PicoSwitch, permalink al commit revisado](https://github.com/Gezine/CivSwitch/blob/f6b0f2bd285e7b32c0a1968181046f18edd79708/PicoSwitch/README.md) — placas, pipeline de compilación, dependencias y variantes.
4. [README de installer-creator, permalink al commit revisado](https://github.com/Gezine/CivSwitch/blob/f6b0f2bd285e7b32c0a1968181046f18edd79708/installer-creator/README.md) — efecto sobre guardados, inputs y límites descritos.
5. [Release CivSwitch 1.0](https://github.com/Gezine/CivSwitch/releases/tag/1.0) — tag `bfb0ffa`; v2 del 2026-11-05 menciona una corrección de inestabilidad del Pico en Switch 1 y v3 del 2026-11-14 añade variantes JIS. Esto describe cambios del release, no una matriz de pruebas Mariko.
6. PDF local de tareas Project Zero, páginas 6–7 — prompt y criterios de aceptación de U3. Las imágenes renderizadas de consulta se incluyen en `_review_pdf/`.

No se incluyeron enlaces a tutoriales de terceros como evidencia de compatibilidad. No se copió código fuente ni se descargaron binarios al paquete U3.




