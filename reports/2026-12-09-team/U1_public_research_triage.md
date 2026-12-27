> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial issuer-only; DHCP lp2p only; NFC 0x57160 destructor, roots 0x534e4/0x53584/0x531dc; OOM callback set; cert callback every mode; value 7=shareddata:/ prefix.

> **Correction 2026-12-27 (alfredo36101, verified):** Cert callback +0x80 is FALSE_ALARM: pointer equals function entry (23.0.0 0x1940010, 23.5.0 0x1940ffc, 23.6.0 0x19424d0, marker e7ffdefe before entry). Starts 0x193ff90/0x1940f7c came from a copy without the 0x80 NRO header. Crash/skipped-check conclusions built on the mismatch are withdrawn. Address convention: NRO VA = ELF VA + 0x80. Empty serial issuer-only; DHCP lp2p only; NFC 0x57160 destructor, roots 0x534e4/0x53584/0x531dc; OOM callback set; cert callback every mode; value 7=shareddata:/ prefix.

# U1 — Seguimiento de investigación pública y triaje

**Fecha de corte:** 9 de diciembre de 2026  
**Tarea:** U1 — Public Research Monitoring & Triage  
**Destino objetivo del proyecto:** Nintendo Switch V2 / Mariko, Horizon OS 23.0.1 (declarado por el propietario; no autenticado independientemente)  
**Tipo de trabajo:** revisión documental de fuentes públicas. No se ejecutaron pruebas en consola ni se reprodujeron exploits.  
**Veredicto del proyecto:** **NO JAILBREAK DEMONSTRATED**.

## Resumen ejecutivo

Este triaje revisó avisos oficiales, el registro CVE emitido por Nintendo/CNA, documentación pública de terceros y el estado publicado del proyecto. El registro CVE atribuye a CVE-2026-82079 un desbordamiento de búfer en la función de red inalámbrica local de Nintendo Switch, declara afectadas las versiones anteriores a 23.0.0 y recomienda 23.0.0. El aviso público de Nintendo usa un título más general sobre posible filtración de información por proximidad. La versión objetivo declarada 23.0.1 es posterior a la corrección, pero el registro no desglosa revisiones de hardware: la aplicabilidad específica a Mariko/T210B01 y cualquier prueba en esa consola siguen sin confirmarse.

También se registraron dos afirmaciones públicas de ejecución en contexto de Switch: CivSwitch informa pruebas en Switch 1 con firmware 22.5.0 y en Switch 2 con 20.4.0/23.0.1; el autor de ns2jb informa un ensayo adicional en Switch 1, pero sin especificar modelo ni firmware. Ninguna fuente demuestra Mariko con Horizon 23.0.1. Las afirmaciones de autores se conservan como afirmaciones atribuidas, no como resultados reproducidos por este triaje.

El repositorio público del proyecto, actualizado el 7 de diciembre de 2026, mantiene que no hay vulnerabilidad reproducible ni jailbreak software-only demostrado, y que la identidad exacta del SoC de la consola objetivo sigue sin verificarse. Esto es el estado declarado por el proyecto, no una auditoría independiente.

**Conclusión:** U1 no aporta evidencia de jailbreak en Mariko/23.0.1. El estado permanece **NO JAILBREAK DEMONSTRATED**. “No demostrado” no significa que se haya probado la inexistencia de vulnerabilidades.

## Alcance, método y etiquetas

Se revisaron fuentes públicas accesibles el 9 de diciembre de 2026: historial oficial de actualizaciones de Nintendo, índice y PDF de avisos de seguridad de Nintendo, páginas públicas de GitHub del proyecto y de CivSwitch, la publicación técnica del autor de ns2jb, y documentación local anterior del proyecto. Se consultó la página pública de Switchbrew mediante resultados indexados y se contrastó con la auditoría local fechada el 29 de noviembre de 2026.

No se descargó ni ejecutó código, no se envió tráfico a una consola, no se adquirió firmware, no se usaron claves, y no se trataron afirmaciones de compatibilidad como verificación. La revisión es documental y no reemplaza la verificación de binarios originales ni pruebas autorizadas en el hardware objetivo.

Etiquetas usadas:

- **CONFIRMADO (fuente):** la fuente citada afirma directamente el hecho indicado; no implica validación independiente del dispositivo.
- **PARCIALMENTE CONFIRMADO:** parte de la afirmación tiene respaldo identificable, pero falta confirmar alcance o reproducibilidad.
- **NO CONFIRMADO / NO PROBADO:** la evidencia revisada no cierra la cuestión para Mariko/23.0.1.
- **NO LOCALIZADO:** no se encontró en las fuentes consultadas; no significa que no exista.

## Hallazgos

### 1. CVE-2026-82079 y corrección de Horizon 23.0.0

**Fuentes y fechas:** registro CVE-2026-82079 en el repositorio oficial CVE List V5, publicado por el CNA Nintendo el 10-09-2026; índice de avisos de Nintendo; historial oficial de actualizaciones.  
**Estado:** **CONFIRMADO en el alcance genérico publicado para Nintendo Switch; Mariko/T210B01 NO CONFIRMADO por separado.**

El registro CVE identifica CWE-121 (desbordamiento de búfer en pila) y describe un problema en la funcionalidad de red inalámbrica local que podría permitir ejecución de código bajo las condiciones descritas por el CNA. Su campo de producto/versiones especifica Nintendo Switch `<23.0.0`; la solución indicada es actualizar a 23.0.0. Este es el registro atribuido a Nintendo, no una reproducción independiente de U1. Nintendo presenta el aviso público bajo el título “Potential Nintendo Switch Console Information Leak Due to Proximity-Based Remote Attack” y advierte que los resúmenes pueden omitir detalles técnicos deliberadamente. La diferencia de detalle entre título/resumen del aviso y descripción técnica CNA queda atribuida a cada fuente; no se interpreta como una contradicción de que sean dos fallos distintos.

Nintendo fecha 23.0.0 el 9 de septiembre de 2026 y 23.0.1 el 30 de septiembre. La nota de 23.0.1 trata un problema de rendimiento introducido en 23.0.0; el historial señala que cada actualización incluye las mejoras anteriores. Así, 23.0.1 es posterior a la solución publicada. El registro no enumera una revisión de consola concreta ni demuestra que un Switch V2 Mariko haya sido vulnerable antes de la corrección. U1 no reprodujo el fallo, no probó paquetes, y no infiere que 23.0.1 sea vulnerable.

**Discrepancia detectada en archivos existentes:** el `reports/vulnerabilities.json` local presenta la descripción genérica como “potential information leak”, atribuye el mapeo `ldn/lp2p` a Switchbrew y llama inferido al rango anterior a 23.0.0. El registro CNA oficial consultado sí especifica CWE-121 y el rango `<23.0.0`. El archivo local no se modificó; esta diferencia se registra para que el responsable actualice la fuente de datos del proyecto en una revisión separada.

### 2. CivSwitch: afirmaciones de compatibilidad y pruebas publicadas

**Fuente y fecha:** repositorio público de CivSwitch; README sin fecha de publicación visible; la publicación del autor de ns2jb señala que CivSwitch se publicó el 1 de noviembre de 2026.  
**Estado:** **PARCIALMENTE CONFIRMADO para las pruebas que el proyecto atribuye a sus autores; Mariko/23.0.1 NO CONFIRMADO.**

El repositorio describe una cadena basada en el cartucho físico de *Civilization VII* versión 1.0.0 y afirma compatibilidad amplia con firmware 20.x hasta 23.0.1. En la sección de pruebas distingue Switch 1 en 22.5.0 y Switch 2 en 20.4.0 y 23.0.1. El flujo publicado requiere un accesorio USB-HID externo basado en RP2040/RP2350, por lo que no se clasifica aquí como una ruta puramente software sin accesorio.

La evidencia pública revisada no atribuye la prueba de Switch 1 a una revisión Mariko ni demuestra una prueba de Switch 1 con Horizon 23.0.1. La afirmación general de compatibilidad no sustituye esos datos. Tampoco se reprodujo el comportamiento en este trabajo.

### 3. ns2jb: alcance de Switch 2 frente a la mención de Switch 1

**Fuente y fecha:** publicación técnica de Sammy Hajhamid, 21 de octubre de 2026; repositorio público descrito como herramienta para Switch 2.  
**Estado:** **PARCIALMENTE CONFIRMADO como afirmación del autor para Switch 2; Switch 1/Mariko NO CONFIRMADO.**

El artículo describe ns2jb como un jailbreak software-only tethered para Switch 2 en Horizon 23.0.1 y afirma que también se probó en una Switch 1, pero que esa variante no estaba empaquetada. No se identifica en esa afirmación el modelo de Switch 1, el SoC, la versión exacta de Horizon ni evidencia reproducible que permita atribuirla a Mariko.

Por ello, la demo principal de Switch 2 se mantiene separada del objetivo Switch V2/Mariko. La frase sobre una prueba en Switch 1 es una pista atribuida al autor, no confirmación de compatibilidad con Mariko ni con 23.0.1.

### 4. Estado público del proyecto y brecha de artefactos

**Fuente y fecha:** repositorio público Project Zero, `RESEARCH_SUMMARY.md` consolidado el 7 de diciembre de 2026; Issue #5 sobre triaje de investigación pública, abierto el 30 de octubre y comentado entre el 1 y el 3 de diciembre de 2026.  
**Estado:** **CONFIRMADO como declaración del proyecto; no es verificación independiente.**

El resumen público declara que no se ha demostrado una vulnerabilidad reproducible ni un jailbreak software-only; la versión 23.0.1 y la revisión Mariko de la consola son datos reportados por el propietario, y la identidad exacta del SoC no está verificada. Issue #5 registra CVE-2026-82079 como pista pendiente de determinar en cuanto a alcance exacto de hardware, alcanzabilidad en stock y reproducción independiente. También señala la necesidad de artefactos auténticos y verificables para cerrar algunas preguntas.

La versión rastreada de `RESEARCH_SUMMARY.md` en la carpeta `switch/Collected/07_ProjectZero_Git_Repository` está consolidada el 7 de diciembre de 2026. El checkout Git local está en `20a061fc5b1cf01c7ebf2e54fbeb6bbf66efae3d` (commit del 8 de diciembre); los tres documentos de evidencia U1 consultados estaban limpios respecto a HEAD, aunque el checkout tenía otros cambios sin confirmar que no se tocaron. La instantánea separada de `D:\project-zero-switch-mariko-main` sí conserva un resumen antiguo del 31 de octubre y no tiene `.git`. Para el estado actual se contrastaron el checkout y la página pública; ambos son declaraciones del mismo proyecto, no dos validaciones independientes.

### 5. Inventario histórico existente: no equivale a nuevos hallazgos de U1

La auditoría local `reports/mariko_23_0_1_comprehensive_audit.md` (29 de noviembre de 2026) registra 12 entradas históricas y limita explícitamente sus conclusiones por plataforma. U1 no reanalizó sus binarios ni eleva esos registros a fallos actuales de Mariko:

- Fusée Gelée/CVE-2018-6242: la auditoría recoge documentación técnica de exclusión de Mariko por la BootROM parcheada; no es una prueba de la consola concreta.
- Cuatro CVE históricos de WebKit (CVE-2016-4657, CVE-2017-7005, CVE-2016-4622 y CVE-2018-4441): los mapeos de versiones Switch proceden de Switchbrew; los avisos Apple/NVD no demuestran por sí solos que el mismo componente o defecto exista en Switch. Aplicabilidad exacta a Mariko no verificada.
- sm:hax, nspwn y nvhax: registros históricos comunitarios, sin confirmación de aplicabilidad a Mariko/23.0.1 en la auditoría.
- UAF en `svcWaitSynchronization`/`svcReplyAndReceive` y Broadpwn/CVE-2017-9417: la fuente comunitaria citada advierte que la explotación en hardware Switch no fue probada.
- “Memory Controller not properly secured”: correcciones históricas descritas por fuente comunitaria; sin prueba específica de Mariko/23.0.1.

La auditoría local y el inventario JSON son referencias del proyecto, no pruebas físicas. La revisión ampliada encontró un checkout Git completo dentro de `switch/Collected/07_ProjectZero_Git_Repository`; contiene `RESEARCH_SUMMARY.md`, `research/agents/05-independent-auditor.md` y `reports/vulnerabilities.json`. El memo del “independent auditor” es un documento interno del proyecto y no se presenta como revisión externa independiente. El índice `switch/SWITCH_RESEARCH_INDEX.md` y `switch/Collected/README.md` describen una colección extensa de informes, extracciones y paquetes.

La carpeta `D:\Adam reports\switch` contiene 20.558 archivos, entre ellos firmware/NCA y otros artefactos. U1 usó solo documentos y datos públicos pertinentes; no abrió ni incluyó firmware, binarios, claves o archivos de credenciales. El archivo `prod.keys` aparece en el inventario del directorio raíz y no fue leído ni copiado. La auditoría no significa que cada archivo de esa colección se haya inspeccionado individualmente.

## Registro de fuentes

| ID | Fuente | Tipo | Uso y limitación |
|---|---|---|---|
| S1 | [Nintendo — historial de actualizaciones de Switch](https://en-americas-support.nintendo.com/app/answers/detail/a_id/43314/~/nintendo-switch-system-updates-and-change-history) | Primaria | Fechas y notas oficiales de 23.0.0/23.0.1; fuente del fabricante. |
| S2 | [Nintendo — índice de avisos de seguridad](https://www.nintendo.com/security-advisories/en/index.html) | Primaria | Entrada de septiembre de 2026 y alcance resumido. Nintendo advierte que puede omitir detalles técnicos. |
| S3 | [Nintendo — aviso PDF del 10-09-2026](https://www.nintendo.com/security-advisories/assets/pdf/20260910e.pdf) | Primaria | URL directa identificada; el extractor utilizado no devolvió texto legible del PDF, por lo que no se atribuyen detalles exclusivos a su contenido. |
| S4 | [CVE-2026-82079 — vista legible de Cloudflare Radar](https://radar.cloudflare.com/zero-wire/cves/CVE-2026-82079) | Secundaria de contraste | Corroboración legible de campos atribuidos al CNA; la fuente de autoridad revisada es S11. No prueba una unidad Mariko. |
| S5 | [CivSwitch — repositorio público](https://github.com/Gezine/CivSwitch) | Primaria respecto a lo que afirma el proyecto | README: afirmaciones de compatibilidad y tabla de pruebas; no se reprodujeron. La fecha del README no está clara. |
| S6 | [Sammy Hajhamid — artículo sobre ns2jb](https://pepsipu.com/blog/2026-10-switch2-jailbreak-ns2jb/) | Primaria respecto a la afirmación del autor | Publicación fechada 21-10-2026; mención de Switch 1 sin modelo/firmware verificables. |
| S7 | [ns2jb — repositorio público](https://gitlab.com/pepsipu/ns2jb) | Primaria respecto al proyecto | Se describe como proyecto para Switch 2; no se ejecutó código. |
| S8 | [Project Zero — repositorio](https://github.com/KriskoAdam/project-zero-switch-mariko) y [RESEARCH_SUMMARY.md](https://github.com/KriskoAdam/project-zero-switch-mariko/blob/main/RESEARCH_SUMMARY.md) | Primaria respecto a declaraciones del proyecto | Estado consolidado 07-12-2026; no es validación independiente. |
| S9 | [Project Zero — Issue #5: triage público](https://github.com/KriskoAdam/project-zero-switch-mariko/issues/5) | Primaria respecto a la discusión del proyecto | Documenta preguntas aún abiertas y necesidad de evidencia; no prueba técnica independiente. |
| S10 | `reports/mariko_23_0_1_comprehensive_audit.md` y `reports/vulnerabilities.json` | Documentación local del proyecto | Auditoría e inventario histórico. El JSON deja el rango de CVE-2026-82079 como inferencia y su descripción resumida difiere del registro CNA; ver discrepancia arriba. Los originales se preservaron. |
| S11 | [CVE List V5 — registro CVE-2026-82079](https://raw.githubusercontent.com/CVEProject/cvelistV5/main/cves/2026/82xxx/CVE-2026-82079.json) | Registro CVE/CNA primario en repositorio oficial | Confirma asignador Nintendo, CWE-121, rango `<23.0.0` y solución 23.0.0; no especifica revisión Mariko. Revisado 09-12-2026. |
| S12 | `switch/Collected/07_ProjectZero_Git_Repository/RESEARCH_SUMMARY.md` | Documento del proyecto | Consolidado 07-12-2026; HEAD local `20a061f`, sin cambios en este archivo. Declaración del proyecto, no confirmación independiente. |
| S13 | `switch/Collected/07_ProjectZero_Git_Repository/research/agents/05-independent-auditor.md` | Memo interno del proyecto | Reitera que ns2jb no establece Switch V2/Mariko; autoría interna, no auditoría externa. |
| S14 | `switch/Collected/07_ProjectZero_Git_Repository/reports/vulnerabilities.json` | Inventario estructurado del proyecto | 12 entradas y fuentes declaradas; incluye el resumen menos específico de CVE-2026-82079 señalado como discrepancia. |
| S15 | `switch/SWITCH_RESEARCH_INDEX.md` y `switch/Collected/README.md` | Índices locales de archivos | Mapa de colección para selección de fuentes; describen extracciones y artefactos que no se incluyeron en U1. |
| S16 | `Project_Zero_Team_Tasks_EN_ES_Codex.pdf`, guardado en `U4_Research` | Prompt de tarea | Instrucciones de U1 y criterios de aceptación; copia del PDF incluida en paquete como referencia. |
| S17 | `U1_ROUTE_AUDIT.csv` y `U1_PACKAGE_MANIFEST.txt` | Inventario de procedencia/paquete | Registran las comprobaciones de rutas, contenido incluido y exclusiones; no son evidencia técnica de vulnerabilidad. |

## Fuentes inaccesibles o parcialmente legibles

- El PDF oficial de Nintendo (S3) fue localizado, pero el extractor web no expuso texto legible; se usa el índice oficial para el resumen y el historial oficial para las versiones.
- Las páginas directas de Switchbrew sobre 23.0.0, 23.0.1 y la lista de fallos no cargaron en el extractor. Los resultados indexados y la auditoría local aportaron contexto parcial; no se trataron como revisión completa de esas páginas.
- La interfaz web de CVE.org y la página de NVD no devolvieron contenido legible. El registro fuente sí fue accesible en el repositorio CVE List V5 de CVEProject (S11); Cloudflare (S4) solo se usó como contraste secundario. No se atribuye a NVD una revisión que no fue legible.
- No se revisaron Discord, mensajes privados ni contenido fuera de las rutas y fuentes públicas indicadas.

## Brechas y próximos pasos

1. Verificar, mediante documentación pública o autorización del autor, si CivSwitch se probó en Switch 1 Mariko y con Horizon 23.0.1; mantener separadas las pruebas de Switch 2.
2. Solicitar una referencia verificable para la mención de Switch 1 en ns2jb: modelo, versión de Horizon, condiciones de prueba y artefactos reproducibles no propietarios. Hasta entonces, conservarla como pista no confirmada.
3. El dato CVE/CNA ya está accesible en CVE List V5; queda pendiente únicamente hallar una fuente pública que desglosa aplicabilidad Mariko/T210B01, sin inferirla del producto genérico “Nintendo Switch”.
4. Si se comparan versiones, utilizar artefactos y metadatos de procedencia verificable para 23.0.0 frente a 23.0.1. Una muestra 23.5.0 no establece por sí misma el contenido de 23.0.1.
5. Para futuras consolidaciones, comparar el checkout local (HEAD 20a061f del 8 de diciembre; otros archivos tienen cambios sin confirmar) con la rama remota antes de actualizar datos de proyecto. Los documentos U1 usados aquí estaban limpios respecto a HEAD.
6. No hacer experimentos de memoria, tráfico malformado ni pruebas de explotación en una consola física para resolver estas brechas.

## Cinco pasadas de revisión

1. **Rutas y fuentes:** comprobé todas las rutas registradas pertinentes. U1 estaba vacío antes de crear sus archivos; el PDF está en U4 y hay copia dentro del paquete. El checkout de referencia está bajo `switch/Collected/07_ProjectZero_Git_Repository`; la instantánea raíz no tiene `.git`. Las rutas directas antiguas `Adam reports/BrowserDll_23.0.0` y `BrowserDll_23.5.0` no existen; sí están anidadas bajo `switch/switch/BrowserDll/`. El ZIP `Downloads/Informes_2026-12-06.zip` falta, pero están las carpetas de informes y cinco ZIPs Valtranx.
2. **Alcance de plataforma y versión:** revisé que Switch 1, Switch 2, Mariko y Horizon 23.0.1 no se mezclen; ninguna prueba de Switch 2 se presenta como evidencia Mariko.
3. **Evidencia frente a hipótesis:** atribuí las afirmaciones de compatibilidad a sus autores, usé el registro CNA primario y anoté su diferencia de detalle respecto al dataset local sin alterar ese original.
4. **Confianza y limitaciones:** marqué páginas no accesibles, autenticidad y hardware no verificados, un resumen local antiguo y la distinción del checkout Git. No abrí firmware, binarios o claves ni equiparé “no probado” con “no existe”.
5. **Coherencia y paquete:** comprobé que resumen, fuentes, discrepancias, veredicto y manifiesto concuerdan; el ZIP incluye los apoyos no-MD y excluye el informe MD y material propietario.

## Resultado final

**U1: informe documental completado tras revisar las rutas y el material local pertinente.** El registro CVE primario confirma un defecto de Nintendo Switch corregido antes de 23.0.1 en el rango publicado, pero no determina la aplicabilidad específica a Mariko. Las pistas de CivSwitch/ns2jb siguen incompletas para ese objetivo. Se detectó y documentó una diferencia con el inventario JSON local, preservado sin cambios. No se demuestra una cadena de jailbreak para Mariko/Horizon 23.0.1. **Veredicto: NO JAILBREAK DEMONSTRATED.**



