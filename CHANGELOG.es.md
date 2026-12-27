# Registro de cambios – Passermark

**English:** [CHANGELOG.md](CHANGELOG.md) · [Deutsch](CHANGELOG.de.md) · [Magyar](CHANGELOG.hu.md) · [Français](CHANGELOG.fr.md) · **Español**

> Este registro contiene las versiones desde **1.10.0** en español. El historial completo:
> [CHANGELOG.md](CHANGELOG.md) (inglés) o [CHANGELOG.de.md](CHANGELOG.de.md) (alemán).

## 1.21.7

- Restablecer en el diálogo de impresión: un campo amarillo con símbolo de restablecer está directamente bajo la pestaña de paso y repetición. Restablece todo, también el paso y repetición con paso 2; solo queda la impresora. El método de impresión de Windows también se mantiene - está guardado por impresora y no pertenece al trabajo individual.
- Ventana de plan y póster: el botón «Estándar» de antes es ahora amarillo y se llama «Restablecer al estándar»; descarta también las desviaciones de planes individuales; impresora, archivos y cantidades se quedan.
- Indicación PostScript en Windows: al elegir «PostScript», el diálogo de impresión consulta el controlador una vez en segundo plano. Si el controlador no admite PostScript, bajo «Método de impresión» aparece un aviso de que se envía como ráster; el aviso ante trabajos grandes ya no ofrece «enviar con PostScript» en una impresora así.
- Más puntos de medición en druck-vorschau.log: el envío se registra por partes - preparar, ajustar, guardar, color, controlador; la vista general de pliegos mide el tiempo total desde el clic hasta la ventana y cuánto tarda la ventana en construirse con las imágenes de vista previa; medido además: formatos de página, paso y repetición, y el cambio de impresora.
- Corregido: «Calibrar ...» en la ventana de plan y póster estaba siempre en gris - el botón buscaba una ventana de documento como padre, que la ventana de plan no tiene. Ahora toma una ventana de documento abierta; si no se conoce ningún material, abre la ventana de calibración solo con la impresora.
- El diálogo de impresión muestra en cada impresión si se aplica la calibración de la condición de impresión - «Se aplica en esta impresión ...» o «NO se aplica» con el motivo. El registro del complemento anota core-calibration con la condición y si surtió efecto.
- Con la elección de rollo «Automático» la caja de calibración también muestra algo ahora: si todos los rollos llevan el mismo material, figura su calibración; si no, un aviso. Un rollo sin material no recibe calibración, y la caja lo dice.
- Cancelar el envío en Windows: mientras Passermark envía por el controlador de Windows, queda abierta una ventana de progreso con Cancelar, también en la impresión de plan y póster. Al cancelar, ya nada llega a la cola de Windows, y en el registro figura cancelled con true.

## 1.21.6

- Tableros de prueba: ArgyllCMS genera ahora las tiras de prueba, ajustadas al instrumento de medición elegido, por ejemplo i1Pro, i1Pro3+ o ColorMunki. Rápido unas 250 muestras, completo unas 950, escala de grises 50 o 100. Papel A4, A3, Letter o un tamaño de rollo propio ancho por largo; contenido cuña de gris, las rampas de los tres canales y rojo, verde y azul, más colores mezclados repartidos uniformemente que ArgyllCMS añade. La ventana muestra cuántas tiras salen por página.
- Medición: «Medir tiras ...» abre una ventana de terminal; ArgyllCMS guía tira a tira y avisa de una fila mal medida; después el resultado llega solo a la ventana. Para instrumentos sin modo de tiras existe «campo por campo». Una medición interrumpida se puede reanudar.
- El tablero de prueba pertenece a la condición de impresión: se guarda con ella, así todos miden el mismo tablero; «crear de nuevo» pide confirmación y borra entonces referencia y corrección.
- Impresión: el diálogo de impresión queda para el tablero de prueba en tamaño original; por la impresión de plan hay una entrada propia. Corregido: por la impresión de plan el tablero habría recibido la corrección; ahora está impedido.
- Corregido: la vista previa dúplex del diálogo de impresión dibujaba siempre el reverso en el formato del anverso; los formatos mezclados quedaban apretados. El reverso tiene ahora su propio formato, anverso y reverso aparecen a la misma escala uno junto a otro o uno debajo del otro, y la zona imprimible se dibuja para cada página por separado.
- Método de impresión por impresora en Windows: en el diálogo de impresión, debajo de la impresora, está la nueva línea «Método de impresión»; a elegir: valor de la configuración, ráster automático, ráster con JPEG, PostScript, vectorial. Cada impresora recuerda su método; para todas las demás sigue valiendo el valor de Archivo → Ajustes. Una impresora con impresión directa muestra la línea en gris, porque el PDF va entonces al dispositivo sin controlador. La elección rige en todo lugar donde Passermark imprime por el controlador de Windows, también en la impresión de plan y póster.
- Aviso ante trabajos grandes: si al controlador irían más de unos 1,5 GB de datos ráster, Passermark pregunta antes de enviar; entonces se puede enviar con PostScript (recordado para esa impresora), rasterizar de todos modos o cancelar.
- Corregido: la línea «Ajuste» hacía parpadear el diálogo de impresión: con una ventana estrecha sus campos alternaban entre uno al lado del otro y uno debajo del otro, y el diálogo reconstruía el diseño en un bucle - en cada cambio se redibujaba la ventana y se recalculaba la vista previa, hasta el «sin respuesta» con archivos grandes. La línea mantiene ahora una anchura mínima fija, el texto de aviso simplemente se parte en líneas, la ruta de almacenamiento aparece como información emergente; lo mismo vale para la impresión de plan y póster. La vista previa además solo se recalcula cuando algo cambia de verdad.
- Corregido: la ventana de calibración del diálogo de impresión quedaba enganchada a la ventana principal como diálogo modal; en gestores de ventanas tipo GNOME aterrizaba por ello en la esquina de la pantalla de la ventana principal y arrastraba consigo la ventana principal al moverla. Ahora pertenece a la ventana desde la que se abre, aparece centrada sobre ella en la misma pantalla, se mueve sola y se cierra con esa ventana. Nunca crece más que la pantalla; si falta espacio, el contenido se desplaza. La línea «Calibrado el ...» del diálogo de impresión se actualiza en cuanto se guarda en la ventana de calibración o se cierra.
- Material del dispositivo en la ventana de calibración: en cuanto se elige una impresora, la ventana pregunta en segundo plano qué está cargado; el botón «Leer del dispositivo» vuelve a preguntar. Los rollos de los plotter están en la lista de materiales con su medio, por el complemento, si no por IPP o SNMP; en los plotter está preseleccionado el primer rollo. Los dispositivos con RIP como Fiery o PRISMAsync informan por IPP de qué hay en las bandejas - figura bajo la lista, con el motivo cuando el dispositivo no informa nada. Los tipos de papel del controlador también están en la lista, como «Controlador - ...». La asignación sigue siendo tu elección: la impresión de plan liga la calibración al material del rollo, el diálogo de impresión normal al tipo de papel del controlador, y la denominación de la bandeja no siempre encaja con el nombre del controlador.
- Carpeta de ArgyllCMS: bajo «3 · Medir» figura de dónde viene ArgyllCMS, a su lado el botón «Carpeta de ArgyllCMS ...». Si Passermark no lo encuentra al crear o medir, el aviso ofrece directamente «Elegir carpeta ...»; se puede elegir la carpeta misma o la carpeta bin de dentro, y Passermark recuerda la elección. Lo mismo vale para la medición del papel.

## 1.21.5

- Condiciones de impresión: impresora + material + color o escala de grises. Para cada condición Passermark crea un archivo, sin derechos de administrador. Se busca en este orden: en la carpeta de la administración, nuevo campo «Calibraciones:», por ejemplo un recurso compartido de red; en la carpeta de impresión compartida bajo kalibrierung; si no, con el usuario, con el aviso «guardado solo para ti».
- «Ajuste» en el diálogo de impresión y en la ventana de plan y póster: brillo, contraste, temperatura para esta única impresión; después todo vuelve a 0.
- «Guardar para este material» convierte el ajuste en la corrección fina de la condición de impresión; rige entonces en cada impresión sobre este material, para todos.
- Solo actúa donde Passermark rasteriza ella misma: vías de impresión de complementos y Windows en modo ráster. En las demás vías el campo está en gris, con el motivo debajo.
- Los complementos pueden entregar su calibración: registrarse con calibrate en api.add_route y exigir la versión 1.21.5 en addon.json; el núcleo toma los valores guardados en la primera impresión por material; la curva propia y la tabla de ajustes del complemento dejan de hacer falta.
- Las carpetas de impresión compartidas existentes siguen funcionando; ejecutar una vez más la configuración de la carpeta compartida para que se cree la carpeta kalibrierung.

## 1.21.4

- Registro de cambios en el PDF resultante: cada edición de Passermark queda anotada en el PDF - reglas de color, sangrado, CMYK, reparaciones, mantener RGB, rasterizar, CutContour, imposición y todas las demás herramientas, en el programa, en la línea de comandos y en los flujos de trabajo. Una entrada dice qué se hizo, cuándo y con qué versión; de los ajustes solo aparecen los que se desvían del valor predefinido.
- Guardado en el historial XMP estándar: Acrobat y otros programas también lo muestran, y las entradas de InDesign y otros programas se conservan. Se ve en Propiedades, en la nueva pestaña «Cambios», y en inspect.
- Sin entrada cuando el archivo permanece sin cambios. Los PDF cifrados y los PDF con un XMP dañado se quedan como están; un trabajo nunca falla por el registro. Todavía no incluidas: las ediciones directamente en la ventana - texto y objetos, girar o borrar páginas; no pasan por trabajos.
- La barra lateral puede separarse como ventana propia: recuerda su sitio tras el reinicio; si el monitor está desconectado, vuelve junto a la ventana principal. Iconos propios para separar y acoplar, creados al estilo de los existentes.

## 1.21.3

- Series para las vías de impresión de complementos: una vía puede registrarse para series con api.add_route; Passermark la llama entonces una vez por serie, y job.parts lleva cada plan de la impresión con su PDF, rollo, orientación, cantidad y título. job.copies indica el número de series, job.collate si se ordenan por serie; las copias las hace el dispositivo, como con el controlador de impresora. Si un plan aparece dos veces en una serie, su página está dos veces en ese PDF. Las vías sin este registro siguen funcionando hoja por hoja, para ellas no cambia nada.
- Escala de grises para las vías de impresión de complementos: con la opción de gris activada, Passermark convierte antes cada PDF a gris puro en las impresiones en escala de grises, igual que por LPR desde la 1.21.2, y marca el trabajo en consecuencia; si la conversión falla, no sale nada. Sin la opción todo queda como antes - las vías que generan su gris ellas mismas no necesitan Ghostscript para ello.
- Compatibilidad: api.add_route ignora desde ahora opciones desconocidas; las ampliaciones posteriores no rompen así los complementos existentes. Quien use las nuevas opciones debería exigir la versión 1.21.3 en su addon.json.

## 1.21.2

- Corregido: la impresión en escala de grises por las vías de impresión directa LPR y puerto 9100 no surtía efecto desde la 1.20.3 - el trabajo salía en color. Estas vías no pueden pedir escala de grises al dispositivo, solo IPP puede; hasta la 1.20.2 Passermark rasterizaba antes en gris, y ese paso se perdió con la reestructuración de plan y póster. Ahora el PDF se convierte a gris puro antes del envío; las líneas y el texto siguen siendo vectores, los planos siguen nítidos.
- Si la conversión no está disponible, por ejemplo sin Ghostscript, el trabajo se interrumpe con un mensaje; nunca sale en color.
- La impresión en color por estas vías no cambia; con el controlador de Windows, con IPP y con la vía de impresión de un complemento la escala de grises ya funcionaba.
- En el protocolo druck-direkt.log aparece gray_pdf: true en los trabajos en gris, y el número de bytes difiere del trabajo en color - así se comprueba enseguida en el dispositivo si ha surtido efecto.
- Formas «al formato final»: el sobrellenado ahora sobrepasa también allí la línea de corte - como vector, continuado en espejo o estirado más allá del formato final, igual que con el sangrado generado; el nuevo ajuste «Tipo de sobrellenado» elige. En espejo trae al sobrellenado el contenido del borde invertido; estirado lo expande - con texto en el borde, estirado es la elección correcta.
- El sobrellenado sobrepasa siempre al menos el valor configurado de la línea de corte y crece con la forma si esta sobresale del formato final; el sangrado real del archivo prevalece; con un color fijo de sobrellenado se obtiene un borde uniforme en ese color; la vista previa muestra el sobrellenado.
- Corregido: con las formas «al formato final» faltaba el sobrellenado y el sangrado existente incluso se recortaba. Alrededor del motivo y de la contorno el sobrellenado sigue saliendo de los píxeles vecinos - allí el motivo suele estar sobre fondo blanco y el espejo solo sacaría blanco hacia fuera; por eso el nuevo ajuste solo está disponible para «al formato final».

## 1.21.1

- Un único camino para los rollos: leer de nuevo los rollos en la ventana de plan y póster, consultar los rollos y la impresión pasan ahora por la misma función, que pregunta primero al complemento y luego al dispositivo, como hasta ahora. La ventana de plan y la impresión muestran los mismos rollos, con todos los datos que aporta el complemento, por ejemplo el gramaje; después de leer de nuevo los rollos, el rollo indica «del dispositivo (complemento)» y los papeles aparecen enseguida en la calibración.
- Corregido: en la 1.21.0, los botones para leer de nuevo los rollos y para consultarlos pasaban de largo del complemento y leían los rollos sin él; la impresión ya preguntaba al complemento.
- Corregido: la ventana de configuración de los complementos era demasiado estrecha; el contenido ahora se ve por completo.
- Nueva prueba que comprueba el camino a través de los botones.

## 1.21.0

- Complementos: soluciones para aparatos concretos, por ejemplo un camino de impresión propio, rollos directamente del aparato o una calibración por papel; no forman parte de la instalación y solo se ponen donde se necesitan. Nueva pestaña «Complementos» a la derecha tras «Póster», también por el menú plan y póster y el panel de herramientas.
- Instalación con un clic: los complementos disponibles vienen del repositorio de Passermark en GitHub, cada archivo se comprueba contra su suma de verificación, sin token ni cuenta. Las actualizaciones se buscan junto con la del programa, se preguntan una vez por versión nueva y, a petición, se aplican por complemento automáticamente; los ajustes se conservan.
- Más fuentes en Complementos -> «Fuentes ...»: repositorios GitHub de otros proveedores, con un aviso de que los complementos contienen código; cada complemento solo se actualiza desde la fuente de la que procede. Instalación desde archivo: cualquier ZIP con una carpeta de complemento y su addon.json, también varios complementos en un ZIP; si no hay un archivo de sumas al lado, primero aparece un aviso.
- La eliminación es total: archivos, ajustes, elección del camino de impresión y registro; los ajustes pueden conservarse a petición. Por complemento hay activar/desactivar, ajustes y su propio registro (addon-<id>.log); un complemento defectuoso se apaga durante la sesión, Passermark sigue funcionando.
- Plan y póster: con un complemento instalado para la impresora elegida, la ventana muestra una placa junto a la impresora; allí eliges el camino de impresión (el del complemento o «como ajustado») y abres sus ajustes. Un complemento puede aportar los rollos del aparato y fijar valores por defecto, por ejemplo la orientación; lo que guardaste como ajuste propio prevalece. Sin complemento todo se comporta como en 1.20.3.
- Impresión directa: si el aparato rechaza el rollo, el tipo de papel o el modo de escala de grises, Passermark interrumpe con un mensaje; antes, el trabajo se enviaba igualmente y se quedaba colgado en el aparato o salía en color.
- Herramientas: nuevo grupo «plan y póster» con «rollos de las impresoras» y «complementos».
- Administración: nueva clave de configuración addons; enabled apaga los complementos por completo, online solo la consulta a GitHub, user_sources decide si los usuarios pueden añadir sus propias fuentes, sources prescribe fuentes para todos; los complementos para todos los usuarios van en la carpeta de administración bajo addons/.
- Menor: la herramienta RGB se llama en inglés «Tidy up RGB» en todas partes.
- Para desarrolladores: docs/addons.md (estructura, addon.json, interfaz API 1), docs/addon.schema.json (esquema JSON para los editores), tools/build_addon.py (empaqueta un complemento como ZIP con .sha256) y tools/run_tests.sh (pasa también por las pruebas de los complementos); el setup y el AppImage incluyen ahora los módulos estándar que los complementos pueden usar.
## 1.20.3

- Informar de un error: accesible por el icono de insecto junto a «Ayuda»; de forma anónima (registros limpiados, vista previa editable) a issue.passwright.eu o por el formulario de GitHub prerellenado; se puede apagar en la administración.
- RGB para los RIP: nuevos puntos de comprobación para RGB sin perfil, gris o negro como RGB y perfiles llamativos; «cuidar el RGB» forma parte de «reparar todo» y ahora también es una herramienta que crea un nuevo documento.
- Herramienta «rasterizar ...»: 150, 300 o 600 dpi, solo escala de grises y bordes duros opcionales; crea un nuevo documento consultable antes de imprimir, también desde la línea de comandos.
- Camino de impresión directo al dispositivo (IPP, LPR o puerto 9100) solo como caso especial tras el botón «camino de impresión ...».
- Comprobación más rápida en planos CAD: la comprobación de capas ahora solo lee las órdenes necesarias.
- Corregido en Windows: guardar en la administración instalada ya no se interrumpe, y el interruptor «registros de errores apagados» vale ahora también para druck-windows.log.
- Plan y póster: sin cambios, como en 1.20.2.
## 1.20.2

- Perfiles de comprobación: la comprobación se ejecuta según un perfil que decide, punto por punto, si se informa como error, aviso, nota o no se informa, con valores límite (resolución, cuerpo mínimo, grosor de línea, sangrado, cobertura de tinta, versión PDF/X ...). Incorporados: estándar, offset (siguiendo el PDF/X-4), offset de pliego GWG (GWG2015), impresión digital, gran formato y pantalla; perfiles propios en el editor de perfiles, con importación y exportación en JSON, elegidos en el panel de comprobación o en Documento -> perfil de comprobación. La línea de comandos y los flujos comprueban siempre con «estándar» salvo indicación contraria, así el resultado sigue siendo reproducible.
- Nuevos puntos de comprobación: cobertura de tinta por encima del límite (las áreas se encuentran con Ghostscript), versión PDF/X demasiado antigua, Courier como posible fuente de sustitución, límites de resolución propios para gráficos de trazo.
- Panel de comprobación rehecho para la barra lateral estrecha: los hallazgos agrupados por tipo sirven de resumen, solo los grupos con errores están desplegados; cada hallazgo muestra páginas, mensaje y un enlace de reparación; la vista se elige en una lista desplegable; un nuevo clic en un hallazgo salta al siguiente punto.
- Informe de comprobación en PDF: primero el resumen, después las páginas originales afectadas con puntos enmarcados y numerados; también desde la línea de comandos con inspect --report.
- Reparar todo: repara en una pasada las capas, las páginas HDR, las fuentes, los degradados, las manchas -> CMYK, el RGB -> CMYK, la sobreimpresión y el sangrado, y por último declara el archivo como PDF/X-4; cada paso se puede desactivar antes, y después se ve lo que queda a mano; también disponible como tarea autofix para los flujos y la línea de comandos.
- Plan y póster: el documento abierto se entrega directamente, editado o no, con el botón «Plan y póster» o desde el menú; se comprueba cada archivo de la lista, una columna «comprobación» muestra el resultado por plan, y Passermark pregunta antes de imprimir si hay errores; el perfil de color, el intento y el ajuste de color del controlador se pueden elegir para una sola impresión, para probar, y nunca se guardan.
- Impresión: nuevo interruptor «desactivar el ajuste de color del controlador (solo esta impresión)», vía ICM en Windows y la opción de controlador correspondiente en Linux; una impresión de plan ya no cambia el perfil de color de las impresiones normales posteriores.
- Corregido: «texto más pequeño que ...» indica ahora la página del texto más pequeño; si en una página ya se había informado una imagen demasiado basta, ahora también se informan en ella otras imágenes solo un poco demasiado bastas.
## 1.20.1

- Desacoplar la barra lateral: el botón a la izquierda de la página lleva páginas, comprobación, color, vista previa de salida y edición a su propia ventana; la página en sí se ensancha. Un segundo clic o cerrar la ventana vuelve a acoplar la barra, con la misma pestaña delante.
- La ventana muestra siempre el documento que está delante y cambia con las pestañas de documentos; los resultados de comprobación, ajustes de color y miniaturas se conservan. El tamaño y la posición se recuerdan hasta el final del programa, y los atajos de teclado también funcionan cuando la ventana de la barra lateral tiene el foco.
## 1.20.0

- Sobreimpresión comprobada y corregida: la comprobación informa los objetos que sobreimprimen en blanco como error (desaparecen en impresión) y los textos negros pequeños hasta 12 pt que reservan como aviso (riesgo de registro), ambos con su lugar; «Corregir sobreimpresión» (Comprobación -> transparencia) cambia exactamente esos puntos y no necesita Ghostscript; la prueba de color y la pipeta simulan la sobreimpresión (activado por defecto).
- Vista previa de salida (Color -> vista previa de salida, Ctrl+Alt+Y): separaciones muestran y ocultan cada tinta incluidas las manchas; cobertura de tinta con valor límite - las zonas por encima se marcan en rojo, con el valor máximo y la parte de la página por encima; bajo el ratón, los valores por tinta y su suma.
- Reglas de color (Color -> reglas de color): los textos pequeños y las líneas finas en negro RGB, gris o de cuatro tintas pasan a 100 % K; las manchas se pueden renombrar, unificar («HKS 43 K» / «HKS43K») o convertir a CMYK; los contornos de corte se unifican bajo un nombre (por defecto CutContour), a elección en sobreimpresión.
- Crear sangrado (Páginas -> crear sangrado): los márgenes se reflejan o estiran (por defecto 3 mm), todo sigue siendo vectorial; después el formato final y el sangrado quedan bien definidos; el sangrado existente se respeta, solo se añade lo que falta.
- Margen de seguridad en la comprobación: textos y logotipos a menos de 3 mm del corte dan un aviso con sus lugares; el aviso «sangrado insuficiente» remite ahora a «crear sangrado».
- Sangrado en el diálogo de impresión: si hay sangrado, un aviso muestra páginas y medida y «usar el sangrado existente» viene preseleccionado; el sangrado que falta solo se añade a petición («completar el sangrado faltante al imprimir», apagado por defecto, reflejar o estirar); las marcas de corte se sitúan siempre en el formato final.
- Línea de comandos: nuevas tareas reglas de color y crear sangrado, sobreimpresión como corrección preflight, y los ajustes de impresión doc_bleed, bleed_fill y bleed_mode.
- Corregido: las ventanas aplastadas toman la altura que necesita su contenido; sin fallo al imprimir («_FitHeight»); las etiquetas de campos ya no desaparecen en ventanas estrechas; un sangrado de 0 mm se comporta igual con y sin marcas de corte; la prueba de color y la vista previa CMYK también funcionan con Pillow 10.2 (Ubuntu 24.04); Ctrl+Alt+Y trae la vista previa de salida al frente; dos acciones ya no comparten el mismo nombre interno.
## 1.19.9

- Definir marcos de página (menú Páginas): zona de visualización, sangrado, formato final y marco de objeto como distancia al borde de la hoja en mm, para todas o las páginas elegidas; «Sangrado = formato final + 3 mm» con un clic.
- Buscar y reemplazar (Ctrl+H): reemplaza en la fuente original, con aviso cuando faltan caracteres en la fuente parcial incrustada.
- Comparar antes/después: el archivo guardado junto al estado actual, cambios marcados en rojo, con porcentaje.
- Las imágenes CMYK con perfil incrustado se abren como PDF con ese perfil como output intent.
- Ventanas estrechas: los paneles laterales y las ventanas de ajustes a la derecha (diálogo de impresión, datos variables, separar objetos, CutContour …) se estrechan en lugar de cortar, las etiquetas pasan sobre los campos, los textos se pliegan, los botones se alinean en columnas iguales; la barra de herramientas se reduce a sus símbolos.
- Corregido: medir con Ctrl se ajusta de nuevo a los bordes de imagen y vector, y la cruz aparece en la página bajo el ratón; la prueba de color funciona sin cambiar antes nada en el diálogo (sobre todo en Windows); sin fallo al cerrar mientras corre una comprobación de color o una reparación; solo abrir otro archivo cuenta como última carpeta usada.
## 1.19.8

- Archivo → Exportar como imagen (Ctrl+Alt+E): páginas como PNG, JPG o TIFF, un archivo por página o un TIFF multipágina; RGB, escala de grises o CMYK con perfil de impresión, fondo transparente en PNG. También en la línea de comandos (passermark-cli export) y como paso de flujo.
- El SVG se abre como PDF vectorial mediante rsvg-convert (ahora incluido en el AppImage); la barra de estado indica con qué se abrió, y aparece un aviso cuando se rasterizaron partes.
- Color: el CMYK existente se lee con el perfil de separación del archivo (output intent) en lugar del SWOP por defecto de Ghostscript; la vista previa de color muestra antes y después con el mismo perfil e indica qué caso aplica; en Archivo → Propiedades figuran el perfil de salida, los espacios de color y los perfiles incrustados.
- Los diálogos de archivos se abren en la última carpeta usada (también tras reiniciar), la disposición de páginas sobrevive a un reinicio, y la barra de estado muestra la versión en curso («Actual: v1.19.8»).
## 1.19.7

- Passermark ahora puede actualizarse solo: una etiqueta v… inicia automáticamente las compilaciones de Linux y Windows, y ambas adjuntan sus archivos con la suma de comprobación a la publicación. Una etiqueta con sufijo como v1.19.8-test1 se convierte automáticamente en versión preliminar.
- El texto de la publicación viene de la sección ## 1.19.x correspondiente de los registros (inglés y alemán); el diálogo de actualización muestra exactamente ese texto. Escribe la sección antes de etiquetar.
- Si una instalación no puede actualizarse sola, el diálogo indica el motivo: los archivos aún se están compilando, o Passermark se ejecuta desde una carpeta de código fuente.

## 1.19.6

- Passermark ahora se puede traducir con una tabla, sin tocar código. En Archivo → Ajustes → Idioma, «Exportar plantilla de traducción …» escribe la tabla con todos los textos (CSV o JSON); si hay un idioma seleccionado, su traducción anterior ya está incluida. «Importar traducción …» comprueba el archivo y lo instala para el usuario; los marcadores rotos como {0} se rechazan indicando los textos afectados.
- Las traducciones importadas se guardan como JSON y nunca ejecutan código.
- Nuevos comandos CLI: passermark-cli lang list, export, import, check, install, remove.

## 1.19.5

- La vista vuelve a la misma página y posición tras reordenar las páginas, y también al cambiar entre una y varias páginas y volver.
- La barra de desplazamiento de la vista general del documento vuelve a mostrar el indicador de desplazamiento, igual que las barras de los paneles laterales (Herramientas, Verificación …).
- Barra de herramientas derecha: al estrecharla, el texto se parte primero en dos líneas y solo después desaparecen los títulos; la «?» conserva título y explicación en su información emergente.
- Paneles de Verificación, Edición y Color: los textos de los botones se parten en lugar de cortarse; las pestañas se reparten en varias filas en vez de esconderse tras flechas; las listas y tablas parten su texto. Los números en las pestañas, p. ej. «Text (12)», siguen actualizándose.
## 1.19.4

- Passermark incluye ahora sus propias fuentes: Inter para la interfaz y JetBrains Mono para medidas y formatos. El aspecto ya no depende de las fuentes instaladas en el equipo.
## 1.19.3

### Rediseño de la ventana principal
- Nueva apariencia con barra de título propia (opcional): las pestañas están en el borde arriba a la derecha, la caja de herramientas abajo a la izquierda de la zona de página, plegable con una flecha, y su estado se recuerda entre reinicios. Los grupos de la barra de herramientas se explican con consejos; un clic en el borde vacío va a la ventana de detrás. Con el marco del sistema todo queda como antes.
- Búsqueda de actualizaciones en el menú Ayuda (« Nach Aktualisierungen suchen … »): el icono gira durante la búsqueda y muestra un signo de exclamación rojo cuando hay una versión nueva. Las versiones preliminares solo aparecen con el ajuste de administración. Nuevo icono del programa.
## 1.18.19 – 1.18.37

### Nuevas vistas: doble página y cuadrícula
- Doble página como un libro abierto (página 1 sola a la derecha, luego 2|3, 4|5 …) y cuadrícula de 2, 3 o 4 columnas para una vista general.
- Se elige con el nuevo botón junto al zoom y en Ver → Disposición de páginas; atajos Ctrl+4 página simple, Ctrl+5 continuo, Ctrl+6 doble página, Ctrl+7 cuadrícula. Ctrl+4 ahora selecciona la página simple en lugar de activarla y desactivarla.
- Ajustar a la anchura / a la página se adapta a la disposición; un zoom fijo se conserva al pasar páginas y cambiar de modo.
- La vista de página simple tiene ahora una barra de desplazamiento para todo el documento; arrastrarla pasa las páginas.

### Correcciones
- Fallo al descargar una fuente gratuita.
- Verificación del documento: las fuentes y transparencias dentro de objetos incrustados a veces no aparecían, con resultados variables entre ejecuciones; esos hallazgos ya pueden aparecer donde antes faltaban.
- Salto a otra página al editar cuando el campo del número de página había recibido el foco sin darse cuenta.
- Un ajuste de administración con tipo erróneo da ahora un mensaje claro en lugar de un error del programa.
- Los errores no capturados quedan en el registro como nota, sin mensaje de fallo en el siguiente arranque; si el proceso de render muere, su última salida queda registrada.
- «Horizontal»/«Vertical» en la línea de información de la vista previa sigue ahora el idioma de la interfaz.
- La prueba de imprenta (soft proof) muestra el texto notablemente más suave.

### Interno
- Limpieza de código: funciones largas divididas, comentarios y docstrings en inglés, todos los colores de la interfaz en un módulo de tema, excepciones capturadas clasificadas, y el módulo del visor dividido en partes de vista y ventana principal. Sin otros cambios de comportamiento.
## 1.18.18

### Ventana propia para impresión de planos y pósters
- Planos y pósters abren cada uno su propia ventana, con minimizar/maximizar y su propia entrada en la barra de tareas. Si ya está abierta, una segunda llamada solo la trae al frente. El programa no termina hasta que se cierra la última ventana.
- Ya no hay traspaso: el documento abierto en la ventana principal ya no pasa a la impresión de planos o pósters. Los archivos solo entran con «añadir …», arrastrándolos o al iniciar.
- `passermark --plan [archivos]` y `--poster [archivos]` abren solo esa ventana; si Passermark ya está en marcha, los archivos van a la ventana abierta. En Windows el instalador crea dos entradas en el menú de inicio, en Linux hay dos acciones rápidas en la entrada del programa; el AppImage las toma automáticamente.
- Después de imprimir la ventana permanece abierta en vez de cerrarse: la lista se vacía, los ajustes vuelven al estándar, la impresión queda en el historial. Esc ya no cierra la ventana, para no perder una lista llena por descuido.

### Impresión de producción y de calidad
- La ventana tiene un nuevo conmutador «Calidad». Planos empiezan con impresión de producción (el nivel de calidad más bajo del controlador), pósters con impresión de calidad (el nivel más alto).
- Un material de la misma categoría con calidad propia tiene prioridad, igual que una opción del controlador ajustada a mano.
- Los niveles se ordenan por sus nombres (borrador/rápido hasta alta/mejor), por valores de dpi o mediante 3/4/5 con IPP. Si no se pueden clasificar, queda el valor del controlador.
- La opción de calidad ahora también se reconoce por su nombre visible, p. ej. «Calidad de impresión»; con la prueba `--dry-run` se ve si el controlador ofrece una.
- Para la CLI y los flujos el ajuste se llama `quality_mode` (`production` o `quality`).
## 1.18.17

### Historial de las últimas impresiones en Plan & Poster
- Cada impresión se guarda: archivos, cantidades, orientación por archivo, impresora y todos los ajustes. Los PDF se guardan con ella, así que una impresión anterior se abre aunque el original haya desaparecido o se haya movido. Se conservan como máximo las últimas 50 impresiones, las más antiguas se eliminan solas.
- Reabrir: en el diálogo con el nuevo botón «Historial» o en el menú principal en «Plan & Poster -> Últimas impresiones». La lista actual del diálogo se sustituye por la impresión anterior.
- «Limpiar historial …» está en el diálogo y en el menú; pregunta antes de borrar y muestra la cantidad y el espacio necesario.
- Después de una impresión el diálogo vuelve a tu estándar como siempre. Pero si abres una impresión anterior y cierras sin imprimir, recuerda sus ajustes como últimos utilizados.

## 1.18.16

### Tipo de medio en los pósters
- Si el aparato informa de un medio para el rollo y no hay un tipo de medio correspondiente en el controlador, Passermark ya no exige uno concreto. Sale «Auto» o el valor por defecto del controlador, nunca más el tipo de medio del material – el aparato entonces simplemente toma el rollo elegido. (Cierra el hueco del arreglo de 1.18.15 en aparatos que informan nombres de medio propios que no aparecen en el controlador; algunos controladores IPP informan el rollo con tal nombre y antes el aparato seguía esperando un medio no cargado.)

### La prueba muestra lo que va al aparato
- `passermark-cli plan`/`poster ... --dry-run --json` muestra ahora por trabajo `options` (todos los valores del controlador, exactamente como se enviarían) y `roll_media` (lo que el aparato informa para el rollo). Antes esto no se veía en la prueba.
## 1.18.15

### Impresión de pósters: el medio debe coincidir con el aparato
- Si el aparato informa del medio del rollo cargado, el trabajo exige ahora exactamente ese. Antes el tipo de medio del material acompañaba al trabajo (importación, a mano) – si no coincidía con el nombre en el aparato, el aparato esperaba un medio que no está cargado. Los planos no estaban afectados (sin material).

### Impresión de planos y pósters: de nuevo el estándar después de imprimir
- Después de imprimir, la próxima apertura muestra otra vez los ajustes estándar; solo queda la impresora como estaba. Cerrar sin imprimir recuerda los ajustes como hasta ahora.
- «Guardar como estándar» fija el estándar propio – por impresión de planos y de pósters, sin las desviaciones de planos individuales; los ejemplares son siempre 1.
- «Estándar» restablece inmediatamente todos los campos.

## 1.18.14

### Cuentagotas de color
- Nuevo en el menú «Color», como botón en preparación de impresión y edición, y con Ctrl+Mayús+C: un clic en la página abre una ventana pequeña.
- «Objeto»: texto, superficie, contorno, imagen (con tamaño en píxeles y ppp) o papel.
- «En el PDF»: el color tal como está allí – CMYK con cobertura total, RGB con código hexadecimal, gris, color especial con nombre y tinta, en imágenes el valor de píxel.
- «En impresión»: C, M, Y y K en porcentaje más la cobertura total, calculados con la condición de impresión elegida en la parte superior de la ventana (como en la comprobación de color). Para RGB muestra cuánto CMYK sale de él. Un valor por encima del límite se muestra en rojo.
- «Tomar como CMYK» / «Tomar como RGB»: el color queda ya introducido en Editar -> «Color ...». «Copiar» pone todos los valores en el portapapeles como texto.
- Esc cierra el cuentagotas; después se vuelve al modo anterior.

### Mover en el modo de edición
- La ventana de edición tiene una nueva sección «Mover».
- «Ajustar»: los bordes y el centro de la selección se ajustan al borde de la página, al formato final, a la sangrado, al centro de la página, a otros objetos y a la cuadrícula al arrastrar; una línea guía discontinua muestra dónde. Con Mayús pulsada se arrastra libremente.
- «Cuadrícula»: anchura en mm, medida desde la esquina superior izquierda de la página; 0 desactiva la cuadrícula.
- Las «reglas» se activan automáticamente en el modo de edición y se pueden desactivar allí.
- La barra de estado muestra el desplazamiento y la posición izquierda y superior en mm al arrastrar.
- «Paso a paso»: introducir un valor en mm, pt o px y mover con los botones <- -> ^ v o las teclas de flecha; Mayús mueve diez veces más. Vale para texto, objetos y capas, también con la vista girada. «px» aquí es 1/72 de pulgada, es decir, lo mismo que pt.
## 1.18.13

### Edición de objetos: sin pérdida de texto
- «Eliminar objeto» y «Escalar/Desplazar» reescribían hasta ahora la página entera – con algunos PDF se perdía texto en el proceso. Ahora solo se cambia el objeto elegido en el contenido de la página; el resto queda sin tocar. El resultado es idéntico al píxel al camino antiguo, solo que sin pérdida de texto.

### Impresión sin bordes
- En el diálogo de impresión hay una línea nueva bajo el formato de papel: «Margen: ☐ Imprimir sin bordes». Aparece solo en aparatos cuyo controlador lo ofrece – no importa cómo lo resuelva el controlador: como variante propia de papel (también en Windows), como opción propia del controlador o, en colas IPP sin PPD, con margen 0.
- Si el controlador ofrece un ajuste de hasta dónde se extiende la imagen sobre el borde, está justo al lado.
- PDF con sangrado: el formato final cae exactamente en la hoja, la sangrado real pasa por el borde; la extensión puede entonces ir al escalón más pequeño. Sin sangrado, la página simplemente llena toda la hoja.
- Formatos sin variante sin bordes: la casilla está bloqueada, con un aviso. Al cambiar a un formato que sí tiene sin bordes, este se mantiene activado.
- En flujos: `borderless: true` en el paso de impresión. `passermark-cli caps IMPRESORA` muestra bajo borderless lo que ofrece tu aparato.

### Comprobación del documento
- El aviso de líneas finas (más delgadas que 0,1 mm) está de vuelta – faltaba por error desde 1.18.2.
## 1.18.12

### Datos variables: campos de imagen
- Nuevo botón «+ Imagen» – el contenido es la ruta al archivo de imagen, normalmente de una columna como `{{foto}}`. La columna adecuada (imagen, foto, logo, archivo …) se deduce al crear el campo.
- Rutas: absolutas o relativas a la carpeta del CSV; `\` funciona como `/`, las mayúsculas no importan. Si falta la extensión, se busca solo – `.png`, `.jpg`, `.tif`, `.pdf` y más.
- Formatos: PNG, JPG, TIFF (también CMYK), BMP, GIF, WebP y PDF (primera página). Las imágenes PDF se mantienen como vector, los JPG entran sin cambios en el PDF, las fotos de móvil guardadas en vertical se enderezan, y una imagen usada varias veces se guarda solo una vez en el PDF.
- Encaje: ajustar, rellenar (el exceso se recorta) o deformar; alineación y rotación como en los campos de texto.
- Imagen de reserva: entra cuando la columna está vacía o falta el archivo o está roto. Sin reserva, un campo vacío queda vacío.
- «Comprobar datos» informa con la línea en el CSV: imágenes que faltan o no se pueden leer (sin reserva la generación se interrumpe, con reserva es solo un aviso), dónde se usó una reserva, campos de imagen vacíos y resolución demasiado baja – por debajo de 150 ppi al tamaño de impresión.
- En flujos y en la línea de comandos: `kind: image`, con `fit` y `fallback` – véase docs/cli-api.md.

### Traducciones
- Añadidos: dos textos que faltaban desde 1.18.10/11 (el mensaje «impresora no encontrada» y el aviso sobre «Solo incrustar»).

## 1.18.11

### Materiales de impresión: recorrido de color, origen e importación
- Nueva columna «Color» por material con tres recorridos: **Convertir** – Passermark convierte al perfil, lo predeterminado y como hasta ahora. **Solo incrustar** – no se convierte nada; el perfil del material, si no el de la impresora, va como intento de salida y lo aplica el aparato o el RIP. **Nada** – el archivo sale sin cambios.
- Cada material muestra origen, fecha y «verificado»: creado a mano, adoptado del aparato o importado, con la fecha del último cambio. Lo adoptado queda sin verificar hasta que lo marques – en la lista aparece entonces ⚠ «sin verificar», el diálogo da un aviso.
- **«Adoptar del aparato»** crea como materiales los medios anunciados – cargados y del catálogo –; después ya no aparecen dos veces en la lista.
- **«Importar …»** toma materiales de CSV (separador punto y coma, coma o tabulador) o JSON. Las columnas se reconocen por el nombre, p. ej. Nombre/Material, gramaje/gsm, tipo de medio, calidad y perfil; los nombres idénticos se saltan.
- Línea de comandos: `passermark-cli materials list` y `materials import ARCHIVO [--printer IMPRESORA] [--dry-run]`.
- Corregido: las notas y los valores de corte se perdían al guardar en el diálogo de materiales.

## 1.18.10

### Registros de errores desactivables
- En Archivo → Ajustes está el nuevo grupo «Registros de errores» – activado por defecto.
- Desactivado significa: sin archivo de registro, sin ventana ante errores inesperados o tras un bloqueo, sin lista de tirones. Vale a partir del siguiente inicio.

### Comprobación de los datos variables
- La ventana de datos variables tiene el nuevo botón «Comprobar datos». Antes de «Generar» la comprobación corre automáticamente y pregunta ante hallazgos «¿Generar de todos modos?».
- Se comprueba: texto demasiado largo o alto para su campo, medido con la fuente del campo; columnas vacías; marcadores que no existen ni como columna ni como variable; EAN-13 no válidos y códigos sin contenido.
- Cada hallazgo aparece con su línea en el CSV, p. ej. «Línea 3 · Campo 1: texto demasiado largo: 95,5 mm de ancho, campo 50 mm».
- En un flujo o en la línea de comandos el resultado aparece como aviso. Con códigos no válidos ahora se interrumpe con la lista completa, antes solo con el primer error.

### Formato contra el aparato
- La comprobación del documento compara las páginas con los formatos de papel de la impresora predeterminada. El hallazgo se llama «Impresora».
- Si el controlador admite formatos especiales, es solo un aviso. Los aparatos de rollo informan cuando una página es más ancha que cualquier rollo.
- En la línea de comandos con `passermark-cli inspect ARCHIVO.pdf --check --printer IMPRESORA`.

## 1.18.9

### Registro de impresión: variables de pedido
- En una impresión desde un flujo – incluidos planos y pósters – el registro de impresión anota ahora también «vars»: order, item, qty, product y shop, tal como se pasan.
- Solo se anotan esos cinco valores, como texto sin formato con 120 caracteres como máximo. Nombre del cliente, correo electrónico y meta_… no entran nunca en el registro.
- printlog.csv tiene dos columnas nuevas: order e item. En un CSV existente se amplía solo la línea de encabezado; las líneas antiguas quedan sin cambios.
- Las impresiones sin flujo siguen como hasta ahora – allí no hay vars.
- Línea de comandos: passermark-cli run recibe los valores como --var order=… --var item=… --var qty=… --var product=…, opcionalmente también --var shop=….

## 1.18.8

### Lista de materiales: catálogo de medios del aparato
- Al consultar los rollos, Passermark lee ahora también el catálogo de medios completo del aparato (IPP media-col-database).
- En la lista de materiales los medios cargados aparecen como «(aparato)» y todos los demás creados como «(aparato, no cargado)» – después vienen los materiales propios.
- Si elige un medio no cargado, Passermark envía su tipo de medio al controlador. El diálogo avisa de que está creado en el aparato pero no cargado – cargar el rollo o elegir otro.
- `passermark-cli rolls IMPRESORA` muestra la lista bajo «Creado en el aparato, no cargado:» – con `--json` como `catalog`.
- Limitación: el catálogo solo existe por IPP. Los aparatos que solo hablan SNMP informan únicamente de los rollos cargados.

## 1.18.7

### Ajustes por plano
- Con planos o pósters individuales seleccionados, los cambios solo se aplican a ellos: material, rollo, posición en el rollo, rotación, zona de impresión, margen, escalado y bandas de relleno.
- Sin nada o con todo seleccionado, valen para todos. Encima de los ajustes se indica cuando solo afecta a la selección; en la lista, los planos con desviaciones muestran ✎ con lo que difiere (p. ej. «✎ 200 % · papel de póster mate 180 g»).
- Un plano con material o rollo propio se coloca por separado.
- Escalado: en porcentaje, «canto corto a … mm» o «canto largo a … mm» – el otro canto se ajusta en proporción.

### Materiales
- Los medios de los rollos cargados aparecen ahora automáticamente en la lista, marcados «(aparato)»; los materiales propios se añaden.
- Un material del aparato elige exactamente el rollo con ese medio.
- «Tipo de medio» desaparece del diálogo.

### Envío
- «Un trabajo, una hoja por ejemplar» es el nuevo estándar. Opcionalmente un trabajo propio por ejemplar o un número de copias.

### Vista previa y prueba
- Bajo la lista se renderiza cada hoja impresa en pequeño, con tamaño, rollo y «×3 ✂» – también con planos y pósters de varias páginas.
- En la prueba, la línea de corte aparece ahora también en la salida de texto.

### Línea de comandos y registro de impresión
- `--copies-mode sheets|jobs|count`; `scale_mode`/`scale_mm` para el escalado; `overrides` por número de página para desviaciones de planos individuales.
- El registro de impresión guarda las desviaciones – al reimprimir salen iguales.

## 1.18.5

### Impresión de planos y pósters: corte automático
- La impresión de planos y pósters no se cortaba automáticamente a pesar del ajuste correcto – el error está corregido.

## 1.18.6

### Reconocimiento de rollos mejorado
- El reconocimiento de rollos está mejorado – los rollos leídos del aparato se reconocen con más fiabilidad.

## 1.18.4

### Carpeta de impresión compartida
- Una única implementación en el asistente root (`passermark-admin shared-folder`): crea el grupo y la carpeta, aplica `root:passermark` con 2775 y la ACL predeterminada, e incorpora a los usuarios al grupo. Los enlaces simbólicos se rechazan por razones de seguridad.
- La puesta en marcha pasa por tres vías: install.sh (además el paquete `acl`, el usuario que instala y el usuario de servicio `passermark`), Administración → General → «Configurar carpeta de impresión compartida …» (petición de contraseña, con indicación de estado, funciona también en el AppImage) y `passermark-cli shared-folder [--user NAME] [--status]`.
- Sin `acl`, un archivo creado por otro programa con una umask estricta recibe el grupo pero no es escribible para él — por eso `acl` está ahora en install.sh.
- El setup de Windows crea las tres subcarpetas (`hotfolder`, `ausgabe`, `archiv`) con derecho de Modificar para los usuarios; el resto de ProgramData se lo deja a los administradores — allí están los preajustes de administración, los perfiles de color y los flujos.
- El servicio vigilante corre con `UMask=0007`; `serve --init --system` crea la carpeta de ejemplo bajo `/srv/passermark/hotfolder/beispiel`.
- `serve --check` y las carpetas de salida de la impresión de planos avisan de carpetas bajo `/home`; la elección de carpeta empieza en la carpeta vigilada compartida.
- El manual (docs/cli-api.md) tiene su propia sección al respecto.
- Deliberadamente no incluido: en el primer arranque del AppImage, Passermark no pregunta por la carpeta por sí mismo — sería molesto en cada puesto de trabajo. La puesta en marcha va por el botón de la administración.

## 1.18.3

### Registro de impresión: páginas enviadas (out_pages)
- Passermark ahora escribe `out_pages` en el registro: las páginas enviadas por ejemplar.
- Con dúplex y ejemplares esto da las hojas – con cualquier tratamiento de páginas.
- En las entradas antiguas del registro falta el valor.
- El manual está ampliado.

## 1.18.2

### Preflight: cajas de página, sangrado, protección, PDF/X, campos de formulario
- **Cajas de página:** `UserUnit ≠ 1` es un error; una CropBox más pequeña que la MediaBox o fuera de ella también (el caso ColorWave); una TrimBox fuera de la zona visible o más grande que la BleedBox; páginas giradas y formatos mixtos como aviso.
- **Sangrado:** si el contenido llega hasta el borde del formato final pero la página tiene menos de 2 mm de sangrado, se notifica. La comprobación se hace sobre una vista previa aproximada – los planos sin sangrado quedan limpios; solo avisa si el contenido llega de verdad al borde.
- **Protección:** «impresión no permitida» es un error; solo la baja resolución es un aviso.
- **PDF/X:** el archivo se presenta como PDF/X pero no tiene output intent para ello; un output intent sin perfil incrustado; páginas sin TrimBox.
- **Campos de formulario:** la comprobación dice cuántos no se imprimen. Passermark imprime de todos modos los valores del formulario en su propia impresión – el aviso solo aparece si un campo de verdad no se imprime; la nota sobre NeedAppearances vale para la entrega y las carpetas vigiladas.
- **Páginas vacías** se notifican.
- Los formatos mixtos son solo un aviso, no una advertencia – en juegos de planos son normales los formatos distintos.
- El informe de comprobación ahora lista las cajas de página y el sangrado de la primera página.
- **Para los flujos** hay dos nuevos valores de comprobación: `blank_pages` y `print_allowed`.

### Línea de comandos: plan
- `passermark-cli plan` admite ahora `--roll` (alimentación, nombre en el aparato o ancho, p. ej. `--roll 914`), `--align center|left|right` y `--no-split`.

### Manual
- El manual (docs/cli-api.md) está ampliado en alemán e inglés: impresión de planos y pósters (rollo fijo, material por nombre, posición en el rollo, un trabajo por ejemplar, valores predeterminados de póster), una nueva sección sobre la comprobación y dos ejemplos.

## 1.18.1

### Mensaje al leer los rollos
- El mensaje ahora está en su propia línea bajo la barra de impresora – ya no entre la selección de impresora y los botones.
- Crece como máximo hasta 3 líneas, lo que sobra se desplaza; seleccionar texto y copiarlo con Ctrl+C funciona.
- El mensaje de la ventana «Rollos …» (hasta 5 líneas, también el resultado de «comprobar aparato») y los avisos bajo «metros lineales por rollo» (hasta 4 líneas) funcionan ahora igual.

### Responsive
- Los nombres largos de rollos, materiales e impresoras ya no ensanchan las listas: se acortan, y desplegado se ve el texto completo.
- Con poco espacio, un campo de los ajustes se coloca bajo su etiqueta en lugar de solaparse con su vecino.
- La columna derecha con los metros lineales y los ajustes se desplaza; la línea de separación entre la lista de planos y los ajustes se puede mover, ningún lado se cierra del todo.
- La ventana se puede reducir hasta 640 × 420.

## 1.18.0

### Espacio de trabajo «Plan & Poster»
- Un nuevo espacio de trabajo para la impresión de planos y pósters – también como paso de un flujo y vía `passermark-cli plan` y `passermark-cli poster`. Con `--dry-run` solo se calculan los metros lineales.

### Rollos leídos del aparato
- Por IPP, si no por SNMP; SNMP prueba v2c y cae a v1. Las alimentaciones de tipo «other» con ancho cuentan como rollo; la comunidad se ajusta por aparato.
- Los Roland se consultan aparte; si no, se introducen los rollos a mano.
- En Windows, la dirección del aparato sale de la conexión (puerto IP, TCP/IP o WSD) o se introduce a mano.
- «Comprobar aparato» (probe) consulta puertos, IPP y SNMP y guarda todo como informe JSON. Solo lee, no imprime nada.

### Zona de impresión
- Con dos líneas exteriores se recorta a la exterior; si no, el contenido recibe un margen de 5 mm – modificable por plano.

### Elección del rollo
- Automática: el rollo más estrecho que encaje, elegido por el gramaje del papel del plano o el material – los materiales ahora también por el nombre.
- Fija: cada rollo leído se puede elegir, incluso sin material registrado.
- El tipo de soporte del rollo se pasa al controlador.
- Posición en el rollo: centrado o en el borde (izquierda o derecha); la página impresa siempre es tan ancha como el rollo. En planos, «en el borde» es lo predeterminado; en pósters, «centrado».

### Ejemplares y metros lineales
- Ordenados o sin ordenar, según la lista o el ancho del rollo. «Cortar individualmente» es lo predeterminado: cada ejemplar es un trabajo propio (1/3, 2/3 …).
- Metros lineales en vivo por rollo, aviso cuando el largo restante no alcanza – y quedan en el registro de impresión.

### Herramientas de planos
- Escalado, rotación, bandas de relleno (espejadas, vacías o de un solo color), marcas de corte, elevar las líneas finas, marcas de plegado según DIN 824.

### Herramientas de pósters
- En paralelo sobre el rollo es opcional y ahora está desactivado por defecto.
- Lo más ancho que el rollo se recorta o se divide en bandas con solape.
- Dobladillo, marcas de ojetes, CutContour y marcas de registro para print & cut con la Roland.

### Materiales para Plan & Poster
- Impresión de planos o impresión de calidad; por material gramaje, tipo de soporte, calidad, cantidad de tinta y perfil. Guardados por usuario, con valores predeterminados del administrador.

### Otros
- Salida a carpeta vigilada, p. ej. para VersaWorks.
- Mensajes de error más claros cuando no se encuentra el aparato.

## 1.17.1

### Fusionar con clic derecho (Windows)
- El Explorador inicia un proceso Passermark por cada archivo seleccionado (MultiSelectModel=Player). Sin una instancia en marcha, varios de ellos se convertían a la vez en servidores, porque en Windows `listen()` no falla aunque alguien ya escuche el nombre – cada proceso recibía solo una parte de los archivos. A partir del tercer o sexto intento funcionaba, porque entonces ya había una instancia abierta.
- Ahora hay un bloqueo de arranque (un named mutex en Windows, si no `flock`), antes de cargar Qt: exactamente un proceso se convierte en la instancia principal; los demás esperan y le pasan sus archivos.
- Además, el arranque en Windows comprueba antes de `listen()` si ya corre un servidor. Los archivos se reúnen solo cuando corre el bucle de eventos.
- Probado con 10 procesos iniciados en paralelo en Linux: un servidor, todos los archivos dentro. La parte del mutex para Windows no está probada.

### Insertar página en blanco
- En el menú contextual de la barra lateral de páginas y en el menú Páginas: «Insertar página en blanco – antes de la selección» y «Insertar página en blanco – después de la selección» (Ctrl+Alt+I).
- La página nueva toma el formato, la rotación y la caja trim/bleed de la página vecina. Traducido en todos los idiomas.

### Tirones
- La protección de la rueda del ratón (campos combo, spin y slider) corría como filtro sobre cada evento de la app – casi todos los 0,4–0,5 s al abrir pestañas y ventanas venían de ahí. Ahora se sustituye directamente el `wheelEvent` de esos campos; al arrancar, Passermark comprueba que funciona y, si no, vuelve al filtro antiguo.
- El diálogo de controladores (4–6 s) no era un cuelgue real, sino el diálogo abierto de Windows; ya no se registra en el protocolo.
- Al rasterizar durante la impresión (2–5,7 s), la ventana sigue dibujando entre las franjas – la impresión no se vuelve más rápida por ello.
- `load_settings` solo relee el archivo cuando ha cambiado.
- Primera ventana: el preflight carga urllib/SSL solo cuando hace falta.
- No atacado (exigiría rehacerlo en un hilo o proceso en segundo plano): `get_page` en `page_doc_bleeds` (1–1,5 s), `paintEvent` y la llamada de análisis del preflight en el panel de edición.

### CLI: caída con caracteres que la consola no puede mostrar
- Los informes de caída («→», cp1252) venían todavía de 1.10.4 – `emit` ya estaba corregido. Ahora todas las salidas de la CLI están aseguradas: los caracteres que la consola no puede mostrar se sustituyen en lugar de hacer caer el programa.

## 1.17.0

### Menú Color
- Un nuevo menú principal **Color** (entre Manipulación de documento y Ver) reúne todo lo relativo al color: comprobación de color, Softproof (Ctrl+Y, se configura como antes con Ctrl+Mayús+Y), exportar para la imprenta, conversión CMYK, papeles y mediciones, obtener perfiles estándar y la ayuda breve «La gestión del color en pocas palabras».
- Lo mismo como botones en la barra de herramientas del espacio de trabajo de preparación de impresión.
- El Softproof pasa del menú Ver al menú Color; Ctrl+Y se mantiene.
- Si falta ArgyllCMS (spotread) para medir, el menú de ayuda muestra un enlace con ayuda de instalación.

### Comprobación de color (Ctrl+Mayús+F)
- Una barra lateral como el preflight, pero para el papel: arriba eliges la condición de impresión (material o perfil del sistema); debajo aparece lo que contiene el documento – imágenes RGB por página, la mayor cobertura de tinta por página, colores directos y el output intent presente. Para la condición de impresión ves el perfil o el material y el ΔE2000 respecto al blanco de papel.
- Los hallazgos están en texto claro, cada uno con su botón: convertir, incrustar el output intent, separar de nuevo, medir papel, obtener perfiles adecuados o comprobación del documento. Los hallazgos se pueden pulsar como en el preflight (◀ ▶, marco rojo).
- Se comprueba: presencia de RGB; cobertura de tinta por encima del límite del perfil; output intent ausente o que no corresponde a la condición de impresión; colores directos presentes (solo aviso).

### Exportar para la imprenta
- Un asistente en cuatro pasos: elegir la condición de impresión (material o perfil del sistema), convertir según la recomendación, comprobar (antes y después), guardar.
- El perfil ICC se incrusta siempre como output intent.
- Si el archivo contiene RGB, Passermark pregunta siempre: ¿convertir o entregarlo con su perfil? No hay preselección.
- Opcionalmente Passermark crea un paquete `…_Druckerei.zip`: el PDF, los perfiles ICC utilizados y un informe (condición de impresión, intent, blanco de papel, avisos).
- El resultado es apto para PDF/X-4 según las reglas de Passermark: RGB resuelto, output intent en su sitio, cobertura de tinta dentro del límite. El archivo no se marca como PDF/X-4 y no se valida.
- Deliberadamente no incluido: una comparación de Softproof antes/después en el asistente – el resultado se ve con «Abrir en Passermark».

### CLI: press
- `passermark-cli press entrada.pdf salida.pdf` también hace la exportación para la imprenta en los flujos y los vigilantes: condición de impresión, conversión según la recomendación, output intent siempre incrustado.
- Si el archivo contiene RGB y `rgb` no está fijado, el trabajo se interrumpe en lugar de adivinar.
- El manual de la CLI tiene su propia sección sobre press.

### Papeles y mediciones
- Materiales propios sin derechos de administrador: viven en `~/.config/passermark/materials.json` y se guardan al instante. Los materiales de la administración se quedan; ambos aparecen en todas partes.
- El botón «Medir papel …» crea el papel e inicia la medición enseguida. «Buscar dispositivo» encuentra el aparato X-Rite a través de ArgyllCMS (spotread); si falta ArgyllCMS, se ofrece ayuda de instalación (paquete de Linux, descarga de Windows).
- Los tooltips explican el blanco de papel, el ΔE, la intención de renderizado (intent) y el output intent.
- En el diálogo de administración, la lista de materiales vacía ahora explica los cuatro pasos (crear el papel, medir el blanco de papel, asignar un perfil, elegirlo), en vez de estar en gris sin decir nada.
- Deliberadamente sigue sin incluirse: crear perfiles propios con una carta de pruebas.

### Perfiles estándar
- «Obtener perfiles estándar» carga PSO Coated v3, PSO Uncoated v3 (FOGRA52), FOGRA39/47, SC-B, GRACoL y SWOP desde registry.color.org en tu propia carpeta de ICC.
- No se incluyen en el programa: según el registro, los perfiles ECI solo pueden transmitirse con permiso de la ECI – usarlos e incrustarlos es libre.
- Las sugerencias de perfiles también muestran perfiles estándar aún no instalados; «Aplicar» los descarga y los asigna.

## 1.16.5

### Flujos: condiciones
- **«if» en cada paso:** un paso solo se ejecuta si se cumple su condición.
- **Bifurcaciones:** `{"choose": [{"if": …, "steps": […]}, {"else": …}]}` ejecuta exactamente la rama cuya condición es verdadera.
- **«fail» y «stop»:** fail rechaza el archivo (código de salida 1, código de error `rejected`), stop termina el flujo sin error. Ambos pueden llevar un mensaje, con `${pages}`, `${format}` etc.
- `check` señala los errores de escritura en una condición, con la posición exacta.
- Se puede comprobar: número de páginas, formato, medidas, sangrado, tamaño del archivo, nombre del archivo, errores y avisos del preflight, RGB, colores directos, fuentes que faltan, transparencia, capas y `var.NAME`.

### serve: --init y archivos rechazados
- `passermark-cli serve --init` (o `--init --system`, para todos) crea una plantilla `watch.json`, un flujo de ejemplo y la carpeta `hotfolder/beispiel`. Nunca se sobrescribe nada existente.
- El vigilante lleva los archivos rechazados por una condición a `failed/`, junto con el registro.
- El script de instalación de Linux y el instalador de Windows ejecutan una vez `serve --init --system` después de instalar, si todavía no hay nada.

### Nutzen (step & repeat): paso 2 al imprimir directamente
- El segundo montaje (paso 2) ahora también se aplica al imprimir directamente desde el diálogo de impresión – no solo con `passermark-cli impose`. Nueve tarjetas de visita en medio SRA3, montadas 2×, llegan así también a un SRA3.

### Preflight: hallazgos clicables
- Cada hallazgo nombra su sitio con claridad («página 2 – abajo a la derecha, 40 × 20 mm»).
- Un clic salta hasta él y lo enmarca en rojo; con ◀ ▶ recorres los hallazgos.

### Registro de impresión
- Se activa por usuario en los ajustes, o se impone como administrador (`print_log`: `force`, `dir`, `keep_days`).
- Por trabajo se escribe un JSON con los ajustes exactos, además de un `printlog.csv`. Carpeta por defecto: `printlog`.
- `passermark-cli reprint <log.json>` reimprime el trabajo. Si el original ha cambiado mientras tanto, aparece un aviso.

### Softproof
- En la vista: Ver → Softproof (Ctrl+Y) o con el botón de la barra de herramientas. Se configura con Ctrl+Mayús+Y; los cambios surten efecto de inmediato y el ajuste se recuerda.
- La condición de impresión es un material (por impresora), un perfil de la administración o un perfil CMYK del sistema. Se añaden la intención de renderizado (intent) y la BPC.
- A elegir: simular el color del papel, simular la tinta negra de impresión, usar el blanco de papel medido del material.
- Avisos para el intervalo de colores (los no imprimibles se vuelven magenta) y para la cobertura de tinta por encima de un límite ajustable en %.
- Con un perfil CMYK y Ghostscript la página se separa de verdad, como en la conversión CMYK: el CMYK existante permanece, el RGB y el gris se convierten. Sin Ghostscript, o con un perfil RGB de impresora, se aproxima mediante la imagen de pantalla. Abajo a la derecha se indica siempre qué se está simulando.
### Materiales
- Administración → nueva pestaña «Materiales», guardada con derechos de administrador como los perfiles.
- Por papel: nombre, gramaje, superficie, intención de renderizado, notas y el perfil por impresora (o para todas las impresoras).
- El gramaje y la superficie se rellenan previamente a partir del nombre, p. ej. «ungestrichen 120 g».
- El blanco de papel de tres maneras: con el aparato de medición a través de ArgyllCMS (spotread), con calibración y varias mediciones que se promedian – la dispersión se muestra; desde un archivo de medición (CGATS de i1Profiler o ArgyllCMS, se toma el campo sin color); o a mano como L*a*b*.
- Las sugerencias de perfiles ordenan los perfiles por ΔE2000 respecto al blanco de papel, con la misma superficie e impresora, con valoración y justificación. «Aplicar» asigna el perfil; un perfil del sistema se importa al mismo tiempo.
- Si nada encaja bien, aparece una sugerencia, p. ej. FOGRA52 de eci.org o medir un perfil propio.
- Al eliminar un perfil, los materiales pierden esa asignación automáticamente.
- Deliberadamente no incluido: crear un perfil con una carta de pruebas; los materiales en la línea de comandos (se sigue imprimiendo con el perfil de impresora de la administración).
- install.sh añade opcionalmente argyll a los paquetes apt (de lo contrario no hay aparato de medición en Linux).
### Material en el diálogo de impresión
- Al elegir un material se ajustan el perfil y la intención, y se ve el valor ΔE del blanco de papel al perfil. Al cambiar el perfil a mano, el material se deselecciona de nuevo.
### Material en la conversión CMYK
- El material ajusta el perfil de destino y la intención. El método se recomienda según el archivo: si el archivo ya se creó para ese perfil, el CMYK se mantiene; si se creó para otra cosa (p. ej. FOGRA39), todo se separa de nuevo, con ese perfil de origen si está instalado. La vista previa de color toma el blanco de papel medido.
## 1.15.1
### Nutzen (step & repeat): giro
- Si la rejilla no cabe entera en la hoja en ninguna orientación, gana ahora la orientación con el menor sobrante. Solo después cuenta «mejor sin girar».
- Los datos en vertical ahora se giran y quedan exactamente igual que los datos en horizontal.
- Cambiado igualmente en el paso 2 y para el caso de que una copia ni siquiera quepa sola en la hoja.
- Si todo cabe, sigue sin girarse. «Girar Nutzen: 0°» y «90°» siguen forzando el giro.

### Formatos de papel
- Las medidas ahora vienen siempre primero de la impresora, en este orden: `*PaperDimension`, si no `<</PageSize[b h]>>` de la PPD, si no del nombre o del texto mostrado (p. ej. «8K 270 x 390 mm») – y solo entonces de la tabla.
- Una sola tabla de formatos (papersizes.py) en lugar de tres. Nuevos: SRA4, SRA2, SRA0–1, la serie RA, A7–A10, ISO-B, C0–C10. Los valores existentes siguen igual.
- Una coma en lugar de un punto en la PPD se reconoce: las medidas se toman igualmente, y se avisa.
- Si falta el área imprimible, Passermark toma los márgenes que la impresora tiene en sus otros formatos. En los formatos sin márgenes es la hoja entera.
- El aviso del diálogo de impresión indica la causa y muestra las líneas PPD listas con los valores pt correctos.
- Las impresoras IPP y de Windows recurren al nombre y a la tabla cuando el controlador no dice nada o informa de 0 × 0.
- `caps --json` muestra ahora de dónde saca cada formato sus medidas, y los posibles errores de la PPD.

### Guardar como PDF
- Con «Como el documento» ya no aparece el aviso erróneo de A4. SRA4 y SRA2 están ahora también en la lista.

### JSON legibles
- Los presets guardan a partir de ahora solo lo que se aparta del valor estándar. Un preset de folleto queda p. ej. en `{"handling": "booklet", "sheet": "A3"}`.
- En el menú de la línea del preset está la casilla «Guardar todos los ajustes». Vale para todos los diálogos.
- `passermark-cli tidy archivo.json` acorta presets y flujos existentes. Con `--print` solo muestra; con `--full` vuelve a escribir un preset completo.
- Dos cosas tidy no acorta a propósito: pasos de flujo con `preset` (allí un valor estándar puede sobrescribir el preset adrede) y `layout` en el paso de impresión (los valores que faltan allí vienen del ajuste de administración, no del estándar del programa).

## 1.15.0
### Carpetas de entrada: passermark-cli serve (vigilante)
- `passermark-cli serve` vigila carpetas y envía cada archivo por el flujo asignado. La asignación está en `watch.json` (se toma de `--config`, si no la propia, si no la de todos).
- Tras el procesamiento, el resultado va a `output/`, el original a `processed/`; con errores el original va a `failed/` con un `.log` al lado. Cada uno de estos ajustes también puede ponerse a `""` (no conservar el resultado / borrar el original). Un flujo que solo imprime no conserva resultado por defecto.
- Fiable: un archivo solo se toma cuando lleva `settle` segundos sin cambios; los archivos copiados a medias (`.part`, `.tmp`) nunca se tocan. Cada archivo se mueve primero a `.passermark/` – dos vigilantes sobre la misma carpeta nunca procesan dos veces el mismo archivo, y tras un bloqueo los archivos quedados vuelven al siguiente inicio. Los resultados nunca vuelven a la carpeta de entrada y nunca se sobrescriben (`-1`, `-2` …).
- Opciones: `--check`, `--once` (código 1 si falla un archivo), `--json`, `--quiet`, `--log`.
- Como servicio: `linux/passermark-watch.service` con un usuario propio sin derechos (los pasos están en el archivo); para Windows `windows/watch-task.ps1`, que crea una tarea al arrancar el sistema.

### Carpetas de flujos: ablaeufe → workflows
- La carpeta se llama ahora `workflows`; una carpeta `ablaeufe` antigua se renombra automáticamente en la primera llamada. Si faltan los permisos, Passermark sigue leyendo la carpeta antigua.
- **Carpetas de flujos compartidas:** nuevo en la administración en General → «Más carpetas de flujos», p. ej. un recurso de red. Orden: propia → compartida → para todos; el primer flujo con el nombre es el que vale. Quién puede poner flujos allí lo regulan los permisos de la carpeta (p. ej. un grupo con permiso de escritura) – nadie necesita derechos de administrador para ello. `workflows --dirs` muestra de qué carpeta (user / shared / system) viene cada flujo.

### Paso de impresión
- **`"paper": "auto"`:** con el manejo de páginas «tamaño», el paso de impresión elige el papel que encaja con la página, para folletos dos páginas lado a lado (A5 → A4). Si la impresora no tiene un papel que encaje, un error muestra los formatos disponibles; con step & repeat o póster hay un error claro – allí hay que indicar el papel. Un `paper` vacío funciona como antes (el papel por defecto de la impresora).

### Corregido además
- Las especificaciones de páginas fuera del documento (p. ej. `pages: "1-2"` en un PDF de una página) ahora dan «la página 2 no existe …» en lugar de «list index out of range».

## 1.14.2
### Archivo → Propiedades … (Ctrl+D)
- Cinco pestañas:
  - **Archivo:** nombre, carpeta («Abrir carpeta», «Copiar ruta»), tamaño, modificado el, estado (guardado / modificado / solo en memoria / temporal). En documentos combinados, convertidos o creados a partir de imágenes aparece «Creado a partir de:» con los archivos de origen; en resultados «Resultado de …».
  - **Documento:** versión de PDF, título, autor, asunto, palabras clave, creado con / PDF generado con, creado el / modificado el; cifrado con método, permisos permitidos y denegados; perfil de salida (Output Intent), capas, campos de formulario, comentarios y sellos, marcadores, adjuntos, JavaScript, vista web rápida.
  - **Páginas:** tabla por página con formato, orientación, rotación, formato final y sangrado, y encima un resumen de los formatos.
  - **Fuentes:** nombre, tipo, incrustada, subconjunto, páginas. Las fuentes no incrustadas se resaltan en amarillo.
  - **Comprobación:** errores, avisos y notas con páginas.
- La ventana aparece al instante; los datos del documento se leen en el proceso de análisis y llegan poco después – el programa no se bloquea ni con archivos grandes. En documentos modificados se muestra el estado actual, no el archivo del disco. Los datos son los mismos que en `passermark-cli inspect`, que ahora también entrega los datos adicionales del documento.

### Guía de la línea de comandos (Ayuda, alemán e inglés)
- Secciones nuevas sobre flujos de trabajo (con carpetas de flujos), la impresión (con finishers), `inspect` y la interfaz para otros programas; también se añadieron: el resumen de comandos, consejos nuevos y el capítulo de perspectiva (vigilante, previsto para 1.15).
- Todos los ejemplos se ejecutan de verdad como pruebas, incluidos los JSON de flujo mostrados; solo el ejemplo de impresión se comprueba y no se ejecuta cuando no hay impresora configurada.
- La guía existe por ahora en alemán e inglés; húngaro, español y francés muestran como antes la inglesa.

## 1.14.1
### Línea de comandos: impresión
- **Paso `print` en los flujos:** impresora, papel, bandeja, soporte, dúplex (`none` | `long` | `short`), color (`color` | `gray`), copias, intercalado y rango de páginas – además de todas las opciones del diálogo de impresión (step & repeat, folleto, póster etc.), el perfil de color de la impresora de la administración y opciones de controlador en bruto directamente. `dry_run` no envía nada y solo muestra qué se enviaría.
- Se imprime por el mismo camino que desde el diálogo de impresión: con selección automática de bandeja y los ajustes del fabricante en Windows.
- Los valores se aceptan como valor de controlador, como nombre visible o como un fragmento inequívoco; si algo no encaja, el mensaje de error enumera todos los valores posibles.
- El PDF queda sin cambios tras imprimir – seguir trabajando, guardar o imprimir de nuevo con otros ajustes. Sin `output` solo imprime.
- **Comandos nuevos:** `printers` (impresoras con estado e impresora predeterminada) y `caps <impresora>` (todas las opciones del controlador con sus elecciones, formatos de papel y qué opción es responsable de papel, bandeja, soporte, dúplex, color, bandeja de salida y los finishers – grapado, perforado, plegado, grapado a cabalga, corte, desfase).
- Internamente: la sesión de impresión ahora vive sin Qt en `pdfdruck/session.py` para que la CLI pueda usarla; el programa la recibe vía `gui/common.py` como antes.
- Paquete de pruebas: los flujos 30 y 31 son simulacros (`dry_run`) y participan en «ejecutar todas las pruebas»; en la carpeta propia `ablaeufe-echt-drucken/` hay dos flujos que imprimen de verdad (no se ejecutan automáticamente).

## 1.14.0
### Línea de comandos: flujos de trabajo
- **Varios trabajos seguidos en un archivo JSON versionado** («flujo», versión de formato 1): los pasos se ejecutan uno tras otro, cada uno trabaja con el resultado del anterior. La salida solo se escribe si todo ha funcionado.
- **Comandos nuevos:** `run` (ejecutar un flujo, también con varias entradas – las imágenes y archivos de Office se convierten antes y se combinan con los PDF), `check` (validar sin ejecutar, todos los errores a la vez), `schema` (esquema JSON del archivo de flujo o de un trabajo), `inspect` (información del documento: páginas, formatos, formato final/sangrado, hallazgos del preflight – con `--check`), `version --json` (versión, versión de API y de formato, trabajos disponibles).
- **Variables** en la ruta de salida: `${…}` desde `--var`; integradas `${input}`, `${dir}`, `${stem}`, `${date}` y `${workflow_dir}`.
- **Los errores tipográficos son errores:** los ajustes desconocidos y los tipos incorrectos se notifican, nada cae silenciosamente a un valor por defecto.
- **Para programas externos:** eventos JSON estables (`start` → `step` → `progress` → `step_done` → `done`) y códigos de error fijos (`usage`, `not_found`, `invalid`, `failed`, `cancelled`) con paso y trabajo; la versión de API y de formato está en `version --json`. La interfaz está documentada en [docs/cli-api.md](docs/cli-api.md) (inglés, con resumen en alemán) – el contrato vinculante para programas externos, enlazado desde todos los README.

## 1.13.2
### Diálogo de impresión: vista previa en segundo plano
- **Vista previa sin esperas:** la hoja se monta y dibuja ahora en el proceso de renderizado; la ventana ya no espera por ello. Con un archivo grande, la vista previa tarda 0,001 s en la ventana principal, en lugar de bloqueos de hasta 6 s como antes. Si se cambia algo mientras sigue calculando, solo se dibuja hasta el final el estado más reciente.
- El tiempo de espera sigue ahí: la vista previa no está lista antes de 2–5 s, porque dibujar la página en sí tarda eso. Pero la ventana se puede seguir usando mientras tanto.
- **Varias copias (p. ej. step & repeat):** la página se renderiza una sola vez en lugar de una por copia – aproximadamente el doble de rápido. La imagen se desvía mínimamente por ser una imagen de trama; solo con tramas muy finas se ve un ligero moiré. Para imprimir se sigue usando el original.
- **Sin varias copias** la vista previa es idéntica al píxel a la de antes (comparado para páginas sueltas, 9 en 1, folleto, pliegos y dúplex).
- **Formato final/sangrado** sale ahora de los datos de página sin cargar las páginas; los valores son los mismos que antes.
- **Vista general de pliegos** se calcula también en segundo plano.
- **Todavía en la ventana principal:** cambiar a «Folleto como pliegos» tarda aún unos 0,9 s; la generación de los pliegos no se ha sacado fuera.
- **Vista de página:** las imágenes de página grandes se escalan en bruto inmediatamente al hacer zoom; la imagen nítida llega en segundo plano. El límite superior de la imagen de página sigue siendo de 16 megapíxeles.

### Fusionar en Windows
- **Una ventana:** si llegan varios archivos a la vez, todos caen en la misma ventana. Probado con 12 llamadas simultáneas: 1 ventana, 12 archivos, ordenados por nombre.
- **Botones nuevos:** «Añadir carpeta …», subir/bajar y «Ordenar por nombre». Los archivos también se pueden arrastrar; se muestra cuántos hay dentro.
- **Para muchos planos:** lo mejor es «Enviar a → Passermark – fusionar» – pasa todos los archivos de una vez y se crea una única vez en el primer inicio. Como alternativa, añadir la carpeta entera en la ventana.
- **Barra lateral:** las páginas marcadas se pueden mover. La barra amarilla muestra dónde quedarán; en el borde la barra sigue desplazándose automáticamente.

## 1.13.1
### Corrección de velocidad
- Pequeñas mejoras de velocidad en la nueva vista (renderizado).

## 1.13.0
### Vista más rápida (renovación del renderizado)
- **Renderizado en un proceso aparte:** las páginas las renderiza un proceso en segundo plano (`passermark-cli render-server`); la interfaz nunca espera por él. Solo hay una petición en vuelo, así que al hojear rápido no se acumulan peticiones anticuadas. Si el proceso se cuelga, se reinicia; si no arranca (o el PDF está protegido con contraseña), la vista renderiza dentro del programa como antes.
- **Una imagen por página:** cada página se renderiza una vez con aproximadamente el doble del tamaño de vista; los niveles de zoom hasta ese tamaño y las miniaturas solo se escalan a partir de ella. Las imágenes de una página se descomprimen una sola vez, en lugar de una por nivel de zoom y otra por miniatura.
- **El zoom fuerte renderiza solo la parte visible,** con precisión de píxel incluso con la vista girada. Al 400 % la página está un momento borrosa y luego nítida (antes se ampliaba y quedaba borrosa).
- **Guardar sobre el mismo archivo ya funciona en Windows:** el archivo se lee en memoria y queda libre en el disco.
- **Modo de edición:** al arrastrar, el objeto acompaña semitransparente; al aplicar, las imágenes antiguas quedan como marcadores de posición y se renuevan en segundo plano, primero la página editada. Antes todo se volvía blanco y todas las miniaturas se volvían a renderizar en la ventana principal.
- **La comprobación automática lee los archivos sin cambios directamente** – al abrir se ahorra el volver a guardar en la ventana principal.
- Localizar errores: con `PASSERMARK_RENDER=local` todo funciona como antes – así se comprueba rápido si la causa es el nuevo proceso de renderizado.
- Limitación conocida: soltar un objeto en el modo de edición tarda aún unos 1 s en páginas pesadas (la comprobación de seguridad compara la página antes y después). Un elemento usado en varias páginas puede cambiar en todas por una edición; por eso tras editar se vuelven a renderizar todas las páginas en segundo plano, primero la editada.

## 1.12.6
### Ajustes del preflight
- Pequeños ajustes en «Reducir el tamaño del archivo» (`shrink`) y en las comprobaciones del preflight; traducciones completadas; manual de la CLI (DE/EN) actualizado.

## 1.12.5
### Licencias
- El instalador y el AppImage ahora incluyen todos los avisos de licencia de terceros (paquetes de Python, Qt LGPL-3.0, Ghostscript AGPL-3.0 con referencia al código fuente, bibliotecas del sistema incluidas), consultables mediante la nueva entrada de menú Ayuda → Licencias.
- README: nueva sección sobre licencias de terceros, con el código fuente disponible previa solicitud.
### Documentación
- El manual de la CLI (DE/EN) se ha actualizado con `shrink` y `flatten_softmask`.

## 1.12.4
### Reducir el tamaño del archivo (nuevo)
- Disponible desde la pestaña «Tamaño del archivo» o Documento → «Reducir el tamaño del archivo …», también para archivos que no estén marcados como demasiado grandes.
- Cada medida se puede activar y desactivar individualmente:
  - **Sin pérdidas, activado por defecto:** reescribir (elimina versiones guardadas antiguas), quitar recursos sin usar, fusionar duplicados (fuentes, imágenes, perfiles ICC), eliminar datos de edición y miniaturas, recomprimir imágenes sin pérdidas (también quita el ZIP alrededor del JPEG si queda más pequeño).
  - **Desactivado por defecto:** 16 → 8 bits, eliminar adjuntos, eliminar el contenido de capas ocultas.
  - **Reducción de resolución opcional:** a 300/240/150/100 dpi con umbral y calidad JPEG, medido en la colocación más grande. Las máscaras suaves se escalan a la par.
- El resultado se abre en una ventana nueva y el original permanece sin cambios. Si el resultado no es más pequeño, el archivo se deja tal cual.
- CLI: `passermark-cli shrink in.pdf out.pdf [--set downsample=true --set target_dpi=150 …]`
- Ejemplo: un archivo de 34 MB con el mismo perfil CMYK incrustado 90 veces quedó en 0,5 MB, idéntico píxel a píxel.

## 1.12.3
### Preflight
- **Nueva pestaña «Tamaño del archivo»:** muestra adónde van los bytes: imágenes, fuentes, perfiles de color, datos de edición de Illustrator/Photoshop, miniaturas, adjuntos, contenido de página.
  - También enumera versiones guardadas antiguas, duplicados y las imágenes más grandes con sus dpi efectivos.
  - Advierte de archivos muy grandes (más de 20 MB por superficie A4) y duplicados grandes.

## 1.12.2
### Preflight
- **Degradados transparentes (máscara suave en patrones):** se detectan y se pueden reparar. Algunos RIP/plóteres los imprimen como una zona negra que tapa las imágenes inferiores. La nueva reparación «Convertir degradados transparentes en imágenes (300 dpi)» renderiza solo los degradados afectados, junto con lo que hay debajo, como una imagen opaca. El texto y los vectores superiores permanecen intactos. No hace falta Ghostscript.
- **Fotos HDR (gain map):** una foto HDR de móvil abierta con ambas imágenes ahora se detecta en la comprobación. Reparación: «Eliminar páginas auxiliares HDR …», con tamaño seleccionable y una fusión opcional del gain map.
- **Nueva pestaña «Imágenes y colores»:**
  - Espacio de color por imagen y página (RGB, CMYK, escala de grises, tintas directas), incluido el nombre exacto del perfil ICC y el output intent.
  - Resolución efectiva por colocación, también para imágenes usadas varias veces o dentro de formularios.
  - Tamaño máximo recomendado a 300 y 150 dpi, más la escala máxima por página.
  - Avisos de baja resolución e información sobre contenido RGB y tintas directas.

## 1.12.1
- **Edición: varios objetos y líneas a la vez.** «Escalar / mover …», «Eliminar objeto», «Aplicar»
  (fuente y tamaño) y «Eliminar línea» actúan ahora sobre todos los objetos o líneas elegidos, ya
  no solo sobre uno. Con varias líneas seleccionadas el campo de texto está bloqueado – cambiar el
  texto solo funciona con una línea
- **Edición: cambiar color.** Nuevo botón «Color …» para líneas de texto y objetos vectoriales, a
  elección CMYK (predeterminado, para impresión) o RGB; en los vectores relleno y contorno se
  eligen por separado. El negro 0/0/0/100 sigue siendo negro puro. El color se ajusta directamente
  en el contenido de la página – todo lo que queda fuera de la selección permanece intacto,
  incluidos los objetos que solo heredaron su color
- **Edición: visión general.** Las pestañas muestran la cantidad («Texto (12)», «Objetos (40)»); en
  la pestaña «Objetos» se puede filtrar por vectores o imágenes, con la cantidad por tipo. Con un
  filtro activo, un clic en la página solo selecciona ese tipo
- **Fotos HDR del móvil (iPhone, Android) reconocidas.** Estos JPG contienen junto a la foto un
  mapa de luminancia gris para pantallas HDR. Antes esto se convertía en una segunda página de otro
  tamaño – con colores erróneos en el plotter. Ahora aparece un aviso al abrir; «Reparar» produce
  una página con la foto sin cambios, tamaño seleccionable (como la imagen auxiliar o como está
  guardado en la foto). El mapa de luminancia puede calcularse opcionalmente. Sin pregunta
  (línea de comandos, impresión directa) se repara automáticamente
- **Corregido: tamaño de letra del texto en trayectoria.** Tras cambiarlo, la lista seguía
  mostrando el tamaño antiguo y cada cambio posterior agrandaba de nuevo (24 → 36 → 54 pt). Ahora
  se muestra el tamaño real; los arcos cortos con pocas letras también se reconocen como texto en
  trayectoria. «Aplicar» sin cambios deja la página intacta
- **Corregido: orden Z.** «Un paso adelante» en el objeto superior informaba falsamente «estructura
  de la página no reconocida» – ahora todo simplemente queda como está
- **Corregido: arrastrar texto con el ratón** abortaba con un mensaje de error en algunos PDF (p.
  ej. de Chrome)
- Traducciones añadidas para la disposición de las poses en el diálogo de impresión (inglés,
  húngaro, español, francés)

## 1.11.3
- **Diálogo VDP renovado.** Los datos variables lucen ahora como el diálogo de impresión: cuatro
  secciones numeradas plegables (campos, datos, numeración, salida) y arriba una «Guía» plegada.
  Las explicaciones de los campos son ahora tooltips y solo aparecen bajo el campo con el nuevo
  interruptor «Mostrar textos de ayuda». La nota de salida desactualizada remite ahora al orden
  del diálogo de impresión (Copias, «Siguiente página en cada copia»). El widget
  CollapsibleSection vive en common.py y lo comparten ambos diálogos.
- **Diálogo de impresión sin pestañas.** El selector de modo superior («¿Qué se va a imprimir?»)
  guía ahora en una sola columna continua: preset, modo, panel del modo, escalado («¿Cómo a la
  hoja?»), marcas de corte, papel/salida, finisher, gestión de color. La antigua navegación por
  pestañas desaparece.
- **El Step & Repeat es un modo propio.** «Nutzen» se une al selector de modo junto a hojas
  individuales, varias por hoja, folleto y póster – con texto explicativo como los demás modos.
  La antigua casilla se sustituye por el botón de modo; el panel Nutzen aparece donde los demás
  paneles de modo.
- **«¿Cómo a la hoja?»** el escalado y la orientación forman ahora un grupo: ajustar/tamaño
  original/reducir/personalizado, rotación, rotación automática, centrado, márgenes. La elección de
  escalado es visible y efectiva en todos los modos: ajustar = valor estándar del modo, tamaño original/reducir/personalizado
  anula el escalado del modo – los campos del modo (escalado por celda, escala Nutzen, póster) se mantienen.
- **Espejo y opciones del controlador plegables.** Ambas secciones siguen bien visibles con un
  título claro y solo se despliegan cuando hace falta – todas las opciones sin cambios.
- **Encuadernación de folleto: «Estándar» primero.** El clásico grapado por el lomo («todas las
  hojas intercaladas, plegadas una vez») encabeza ahora la lista de tipos con el nombre claro
  «Estándar» – el contador «hojas por pliezo» solo aparece con «Pliezos agrupados» y ya no sugiere
  un ajuste sin efecto.
- **Secciones plegables uniformes.** Cada bloque de la nueva columna – preset, selector de modo
  («¿Qué se va a imprimir?», «¿Cómo a la hoja?»), marcas de corte, papel/salida, finisher, gestión de
  color, espejo, controlador – lleva el mismo encabezado plegable y del mismo tamaño. Los botones de
  modo van uno debajo del otro: todas las etiquetas se mantienen legibles; el panel del modo se
  reduce al modo visible (sin espacios vacíos). Desde el modo «Nutzen» siempre se puede cambiar a
  otro.
- **Traducciones:** 26 mensajes nuevos/completados por idioma (EN/DE/ES/FR/HU); las cadenas de
  1.11.1 que faltaban en los catálogos ES/FR/HU/EN se han completado. Los presets antiguos siguen
  siendo totalmente compatibles (handling size/multiple/sr se siguen cargando).

## 1.11.2
- **Paso 2: montar la hoja de nuevo.** La hoja terminada del paso 1 se monta una segunda vez en un formato
  destino de libre elección (formatos del dispositivo o medidas propias en mm) – fila por fila, siempre
  centrada, contenido sin cambios; el resultado se puede emitir con un botón como documento nuevo
  (pestaña nueva), la vista previa lo muestra como en el paso 1 y el diálogo se cierra después. El giro
  y la orientación del paso 1 también valen para el paso 2. Rejilla: 0 × 0 = automática (tantas como quepan).
- **Usar las marcas de corte existentes.** En documentos con formato final (TrimBox), los lados
  exteriores del bloque de copias muestran el borde real del documento – las marcas de corte existentes
  permanecen visibles; las marcas propias siguen siendo activables con una casilla como siempre.
- **Montar la rejilla exactamente.** Una rejilla definida (p. ej. 3 × 3) siempre permanece exacta en el
  paso 1 y en el paso 2 – si no cabe en la hoja, se recorta simétricamente por el borde y se avisa,
  nunca se cancela.
- **Formato destino planificado sin márgenes:** p. ej. dos hojas A4 del paso 1 caben limpiamente en un A3.
- La ruta de impresión y la orientación del paso 1 permanecen sin cambios.

## 1.11.1
- **Formatos especiales: solo «Guardar como PDF».** Los formatos propios ya no se envían a las impresoras –
  los controladores y spoolers de Windows a menudo no aceptan tamaños especiales (hojas en blanco, cancelaciones);
  con «Guardar como PDF» (★) siguen siendo plenamente utilizables
- **Recortar: dos modos nuevos.** «Recortar bordes»: recortar la página por los cuatro lados en mm, sin formato
  destino; «Eliminar el espacio blanco»: detecta el contenido visible (incluido el ruido JPEG), el nuevo tamaño
  de página resulta del marco del contenido ± margen (también negativo), el contenido queda 1:1 (solo movido)

## 1.11.0
- **Datos variables – ventanas (grupos de páginas).** En plantillas de varias páginas, cada campo pertenece
  a una ventana (p. ej. «anversos (nombre), reversos (código QR)»); las ventanas se pueden crear, renombrar
  y eliminar – sus campos pasan entonces a la primera ventana. Selección de páginas por ventana: todas,
  impares (anversos), pares (reversos) o intervalos («1,3-5 o impares 1-50»); sin selección propia se aplica
  la capa base «todas las páginas». Distribución «hoja por hoja» (primero todas las páginas con el registro 1)
  o «página por página» (primero la página 1 con todos los registros); indicador «{0} registros → {1} páginas»
  y aviso «– {0} páginas sin ventana!»
- **Vista previa VDP:** formato final en verde, sangrado en rojo; marco interior ajustable (línea guía)
- **Indicador de página «actual / total»** en la barra de herramientas; escribir un número y Enter para ir directo
- **Reglas, medición y formato final permanentes en la barra de herramientas principal** – en todas las
  áreas de trabajo
- **Formato final y sangrado en la vista principal:** borde interior (formato final) en verde en lugar de
  rojo, sangrado como línea de puntos roja discreta en lugar de superficie plena
- **Medición con imán:** con Control pulsado, la cruceta se imanta a las líneas de corte e interiores (borde
  de página, formato final, sangrado) así como a los bordes de imágenes y líneas vectoriales – nunca al
  texto; la cruceta de previsualización se pega al borde hasta que el ratón se aleja claramente; Mayús
  sigue bloqueando horizontal/vertical/45°

## 1.10.7
- **CutContour: formas básicas sin cálculo.** Nueva colocación «Sobre el formato final (sin cálculo)»:
  rectángulo, rectángulo redondeado, círculo … se colocan directamente sobre el formato final (TrimBox, en
  su defecto la página) – sin renderizado, sin detección del motivo, sin procesos de trabajo, en fracciones
  de segundo. Distancia, tamaño, desplazamiento y arrastre con el ratón funcionan como antes. Solo se calcula
  con «Contorno» o cuando la forma se coloca alrededor del motivo o por objeto. Línea de comandos:
  `--set fit=trim`
- **Valor predeterminado en CutContour:** rectángulo sobre el formato final (mientras no haya ajustes
  propios de último uso guardados)

## 1.10.6
- **Corrección Windows: CutContour se quedaba atascado al 0 %** (desde 1.10.5). El cambio de la salida de la
  línea de comandos a UTF-8 se elimina de nuevo; la corrección de «Dividir páginas» se mantiene (mensajes de
  progreso en ASCII puro)
- CutContour: ya no hay error si un cálculo de vista previa llega tarde al cerrarse la ventana
  («expected LP_struct_fpdf_document_t … NoneType»)

## 1.10.5
- **Corrección Windows:** «Dividir páginas» (y toda tarea cuyo mensaje contiene caracteres como «→») se
  interrumpía con `UnicodeEncodeError … cp1252`. La línea de comandos ahora cambia ella misma su salida a
  UTF-8; los mensajes de progreso hacia la interfaz son ASCII puro
- `SECURITY.md`, `CONTRIBUTING.md` y las plantillas de GitHub para informes de errores y sugerencias en el
  paquete

## 1.10.4
- README bilingüe: `README.md` (inglés) y `README.de.md` (alemán), al día (dividir páginas, datos variables,
  introducir datos, todas las tareas de la línea de comandos) y con una nota sobre el estado del proyecto
- Configuración de ejemplo `data/defaults.example.json` con nombres de impresora neutros

## 1.10.3
- **Dividir páginas con el botón derecho:** seleccionar páginas en la barra lateral → botón derecho →
  **Dividir** → «Partir por la mitad verticalmente» / «Partir por la mitad horizontalmente» – al instante,
  solo las páginas seleccionadas, sin página de comparación. «Rejilla / más opciones …» abre el diálogo con la
  selección preajustada

## 1.10.2
- **Datos variables – anverso y reverso:** nuevo «Páginas por registro» (bajo el 2.): 2 = páginas 1+2 →
  registro 1, 3+4 → registro 2 … – tanto si la plantilla tiene 2 páginas como si ya tiene todas las tarjetas
  (p. ej. 200 páginas para 100 tarjetas de visita). Los campos «Solo en estas páginas» ahora conocen
  **impar** y **par**, también combinables con rangos («impar 1-50»). Ejemplo 7: tarjeta de visita con el
  nombre delante y una tarjeta QR detrás
- **Más variables:** {{datum}}, {{zeit}}, {{jahr}}, {{monat}}, {{tag}}, {{wochentag}}, {{kw}},
  {{datum_iso}}, {{datum:FORMAT}}, {{seite}}, {{seiten}}, {{vorlagenseite}}, {{datensatz}},
  {{datensaetze}}, {{datei}}, {{zufall}}, {{zufall:N}}, {{code:N}}, {{uuid}}. El botón **?** junto al
  contenido las muestra todas con un valor de ejemplo, doble clic inserta. Las columnas CSV con el mismo
  nombre tienen prioridad
- Un doble clic en una columna **sustituye** a un {{nr}} sin cambios en lugar de dejarlo delante
- **Dividir páginas** (Páginas → Dividir páginas …, área de trabajo Editar): partir por la mitad
  vertical/horizontalmente o en rejilla, todas/actuales/seleccionadas páginas o rango, solo dobles páginas,
  orden de derecha→izquierda; con vista previa de las líneas de corte. **Dividir dobles páginas** con un clic
  para folletos mal exportados. Sin pérdida (el contenido no se copia ni se rasteriza), las páginas giradas
  tal como se ven; con formato final se divide dentro y el sangrado queda fuera. Línea de comandos: tarea
  `split`
- **Barra lateral:** las miniaturas giran junto con «Girar vista izquierda/derecha»
- **Corregido: abrir desde fuera acababa en una ventana bloqueada** (Windows, botón derecho/doble clic
  mientras una herramienta está abierta en una ventana) – ahora su propia ventana. Causa: abrir en la ventana
  de inicio vacía dejaba una pestaña vacía invisible; ahora se usa la propia ventana vacía. Los resultados de
  una ventana bloqueada también se abren en su propia ventana

## 1.10.1
- **Usar directamente un CSV propio con otros nombres de columna:** Datos variables → Abrir CSV reconoce a
  qué se adapta la tabla («La tabla encaja con: QR – tarjeta de visita»), **Crear campo adecuado** crea el
  código QR con ese tipo. Las columnas se asignan automáticamente – también nombres ingleses, húngaros,
  españoles, franceses y los encabezados de las exportaciones de contactos de **Outlook, Google y Thunderbird**.
  El CSV queda sin cambios
- **Asignar columnas …** en el campo QR con tipo: elegir la columna por dato, «dejar vacío» o automático;
  con vista previa del contenido final. Debajo del tipo se indica qué viene de dónde y qué falta. La
  asignación se guarda en el preajuste (`qr_map`) y también vale en la línea de comandos
- Introducir datos: un CSV con nombres de columna extraños ya no recibe columnas duplicadas; el encabezado
  muestra la asignación («First Name → Vorname»). `datencheck` también reconoce nombres de columna extraños
- Carpeta de ejemplos: `kontakte-outlook.csv` (así se ve una exportación de Outlook); la guía ampliada con
  «CSV propio con otros nombres de columna»

## 1.10.0
- **Introducir datos** (área de trabajo Datos variables, menú Manipulación de documentos, o en el diálogo
  Datos variables bajo el 2.): crear la tabla de datos directamente en Passermark. Las columnas adecuadas por
  tipo – **tarjeta de visita QR (vCard), acceso WLAN, correo electrónico, dirección web, llamada, SMS, cita,
  ubicación**, texto QR libre, **Code 128**, **EAN-13**, texto con columnas propias. Cada fila se comprueba
  al instante (datos obligatorios, dígito de control EAN, diéresis en el Code 128, fecha …), a la derecha el
  código terminado de la fila seleccionada. Pegar desde Excel con Ctrl+V, duplicar filas, rellenar una columna
  con una serie de números (también crea las filas), columnas propias. Guardar como CSV (UTF-8 con BOM, punto
  y coma – Excel lee bien las diéresis)
- **«Usar en datos variables»** adopta la tabla como fuente de datos y crea el campo adecuado
- **Campo QR «Tipo de código QR»:** contenido tal como se introdujo o compuesto a partir de las columnas de
  la tabla (vCard, WLAN, mailto, tel, SMS, cita, geo). El CSV sigue siendo legible; Passermark construye el
  contenido del código al generar
- **Zona de silencio:** el código QR y el Code 128 ahora tienen un borde blanco en el campo (desactivable).
  Sin él, los códigos cercanos a otro contenido se leían mal. *Preajustes existentes: el código QR se vuelve
  un poco más pequeño en el campo por esto*
- **Un EAN-13 con 13 dígitos y un dígito de control incorrecto ahora es un error** (con el número correcto en
  el mensaje) – antes el último dígito se sustituía en silencio
- Línea de comandos: `datenarten`, `datenvorlage <tipo> [archivo.csv]`, `datencheck <archivo.csv> [tipo]`
  (código de retorno 1 ante problemas); en el preajuste `qr_type` por campo QR
- Ejemplos 5 (tarjeta de visita desde una lista de contactos) y 6 (acceso WLAN); la guía «Datos variables»
  con una nueva sección «Introducir datos», guía CLI ampliada
- Las pruebas ahora leen de verdad los códigos generados: QR y EAN-13 con OpenCV (si está instalado), Code 128
  con su propio lector con suma de control
- Corregido: los datos variables usaban «una copia del documento entero por registro» sin elegir la
  distribución en lugar de «el siguiente registro en cada página»







