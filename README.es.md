# Do Assobio ao Lançamento

[Português](README.md) · [English](README.en.md) · [Español](README.es.md)

![Do Assobio ao Lançamento](guia/assets/banner-es.jpg)

[Guía](https://inematds.github.io/musica-com-ia/guia/es/)

🎬 Video (en portugués): https://www.youtube.com/watch?v=M9lFX5_Y_hk

Ya hiciste la pista. ¿Qué documentos y declaraciones te faltan?

[Construir desde cero (PLAYBOOK)](PLAYBOOK.md) · [Políticas y pasos oficiales](docs/POLITICAS.md)

## Para qué sirve este kit

Permite comprobar localmente una ficha JSON y la estructura del archivo WAV PCM que aportes. Utiliza Python 3.10+ y su biblioteca estándar. Funciona sin dependencias, conexión de red, credenciales ni reproducción de audio.

## Instrucciones para una IA

«Lee README, PLAYBOOK y checar.py. Ejecuta las pruebas locales. Revisa mi ficha como texto, señala qué falta y distingue los hechos declarados de las evidencias verificadas. No generes, modifiques ni reproduzcas audio, ni toques música. No conectes servicios, uses APIs ni publiques. No saques conclusiones sobre los derechos».

## Cuánto cuesta

La guía y el kit son gratis, y el verificador corre en tu computadora sin gastar IA. Solo pagas la herramienta de música, el chat de IA o la distribuidora que elijas. En Suno, el uso comercial requiere descargar con un plan de pago. Revisa el precio en el sitio oficial.

- **🧠 IA:** Si quieres, la IA de tu suscripción lee la ficha y te señala lo que falta. Crear o editar la pista en el sitio de música gasta el límite de tu cuenta allí.
- **⚙️ Programa, sin IA:** El verificador revisa la ficha, los documentos y el archivo WAV en tu computadora. Solo necesitas Python, sin internet y sin clave.

## Qué incluye el kit

La CLI, el playbook y la tabla de políticas están en portugués.

- `checar.py` es una CLI de solo lectura.
- `exemplos/ficha.json` es un manifiesto ficticio con elementos pendientes a propósito. No incluye ninguna pista ni comprobantes.
- `tests/test_checar.py` contiene pruebas con silencio temporal que se genera únicamente durante su ejecución.
- `docs/POLITICAS.md` contiene una tabla fechada y los pasos que se deben seguir en las páginas oficiales.
- `PLAYBOOK.md` permite reconstruir el kit desde una carpeta vacía con las instrucciones del propio documento.

Hay tres formas de consultar el proyecto: el itinerario de la guía, el playbook de implementación y el kit local.

## Instalación técnica

Necesitas Python 3.10 o superior. Ejecuta estos comandos en la carpeta del kit.

```bash
python3 --version
python3 -m unittest discover -s tests -v
python3 checar.py exemplos/ficha.json
```

El último comando termina con el código 1 porque el ejemplo es demostrativo y sus documentos y su archivo WAV no existen.

## El proceso, de principio a fin

1. 🧠 Lee las políticas y reúne los documentos con ayuda de `cat docs/POLITICAS.md`.
2. 🧠 Copia la ficha con `cp exemplos/ficha.json minha-ficha.json`. Edita tus datos y rutas. Marca `demonstrativo: false` únicamente en una ficha real.
3. ⚙️ El script comprueba la ficha al ejecutar `python3 checar.py minha-ficha.json`.
4. 🧠 Revisa los documentos y el contenido siguiendo la sección de revisión humana que muestra el comando. Vuelve a ejecutar el mismo comando después de corregir la ficha.
5. 🧠 Decide los siguientes pasos en las páginas oficiales. El kit no incluye ningún comando de publicación.

## Requisitos de la ficha y límites

Todos los campos del ejemplo son obligatorios. Se rechazan los campos desconocidos. Los textos deben contener algún valor, los booleanos deben ser de tipo booleano y la duración debe ser un número finito positivo. Las fechas usan AAAA-MM-DD y la descarga no puede ser anterior a la creación. Las rutas son relativas a la ficha y también se aceptan rutas absolutas. Se rechazan las claves duplicadas en el JSON, `NaN` e `Infinity`.

El campo `ia.nivel` admite `nenhuma`, `assistida` o `gerada`. `componentes` es una lista de textos que solo puede estar vacía para `nenhuma`. `descricao` explica las acciones realizadas. La coherencia estructural se comprueba automáticamente. Una persona debe revisar las contradicciones en el significado del texto. El campo `procedencia.origem` admite `propria`, `remix_proprio`, `remix_terceiro` y `dominio_publico`. El campo `licenca.uso` admite `comercial` o `pessoal`. Los demás textos registran hechos y decisiones de la persona responsable. Los documentos deben existir y ocupar al menos un byte. Su contenido, autenticidad y suficiencia quedan fuera de la validación.

| Comprobación automatizada | Revisión humana obligatoria |
|---|---|
| Campos, tipos, enumeraciones, fechas y presencia de los documentos | Veracidad editorial, identidad, créditos y autorizaciones |
| Coherencia entre el nivel y los componentes declarados | Significado de la descripción del uso de IA y acciones efectivamente realizadas |
| Registro del plan y aviso de asunto pendiente para uso comercial de Suno si no se indica un plan de pago al descargar o si se trata de un remix de terceros | Interpretación de los términos, cadena de derechos, excepciones y licencia aplicable |
| Estructura RIFF, bloques, tasas, alineación y tamaño | Calidad sonora, contenido, autoría y adecuación técnica a cada destino |
| Duración calculada a partir de los bytes con una tolerancia máxima de 0,1 s o 1% | Aceptación final de la plataforma y decisión de publicar |

El formato WAV compatible es RIFF clásico con PCM entero, `fmt` de 16 bytes, mono o estéreo, 8/16/24/32 bits y 8–384 kHz. Extensible, RF64, PCM de coma flotante y formatos comprimidos quedan fuera del alcance. Un archivo rechazado puede ser válido en otros sistemas. Los metadatos que se muestran corresponden a los datos técnicos del encabezado. El programa comprueba las longitudes sin leer las muestras. Un cambio de contenido que conserve la estructura puede pasar la comprobación. El programa no mide el volumen ni detecta IA, plagio o derechos.

En `destinos`, incluye solo los destinos aplicables y al menos una entrada. Usa `spotify` para Spotify por cualquier distribuidora y agrega `distrokid` si usas DistroKid. Usa `youtube_studio` para YouTube Studio. La presencia de texto por sí sola no acredita que se haya realizado la acción. Se rechazan expresiones habituales que indican asuntos pendientes. El significado del texto queda fuera de la validación.

El código **0** indica que las comprobaciones automatizadas de la ficha no detectaron asuntos pendientes. El **1** señala asuntos pendientes en campos, documentos o el archivo WAV. El **2** indica que la entrada JSON, el archivo de la ficha o el uso de la CLI son inválidos. El código 0 no implica aprobación de la plataforma, interpretación de la licencia ni verificación efectiva de los derechos.

## Referencias oficiales

La [tabla de políticas del 24/12/2026](docs/POLITICAS.md) reúne enlaces oficiales de Suno, Google, OpenAI, Spotify, YouTube y DistroKid. Se consultaron las páginas. La generación y la subida de archivos quedaron sin probar.
