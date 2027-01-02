# Geo Homes LLC — Estrategia de contenido para videos cortos

> Copia de seguridad de `claude/estrategia.md` del project "Geo Homes - Content Automation" (actualizada 2026-10-05 con 011 y 012). Copiar esta versión al project para que coincidan. Si el project no está disponible, la tarea diaria usa esta copia.

Leer este documento completo antes de crear cualquier video, guion o caption. Al terminar un video: guardar los guiones en guiones/ del project, subir la carpeta del video al repo y actualizar el Registro de videos (al final).

## Dónde vive cada cosa

- Este project: estrategia (este documento), guiones JSON de los videos de texto y copia del generador (sistema/generar_video.py, logo en base64).
- Repo de GitHub presidents-geohomes/GeoHomesVideos: todo lo publicado y el sistema completo.
  - AAAA-MM/AAAA-MM-DD_NNN_tema/ (ej. 2026-09/…, 2026-10/…) → NNN_ES.mp4, NNN_EN.mp4, NNN_ES_portada.jpg, NNN_EN_portada.jpg y textos.txt (título TikTok, caption, hashtags y música de cada idioma).
  - sistema/ → generadores: musica_video.py (música), portada.py (portadas), generar_higgsfield.py (videos e imágenes IA), montar_episodio.py (episodios de familias), qa_video.py, etc.
  - assets/ → logo_navy.png y logo_white.png (logo con transparencia).
  - musica/biblioteca/ → pistas instrumentales propias.
  - familias/ → paquetes de las series de familias (ver sección al final).
  - escenas/pendientes/ → al subir un JSON aquí, GitHub Actions genera el video con Higgsfield.
  - contenido/ → copia de esta estrategia (contenido/estrategia.md) y de los guiones (contenido/guiones/).

## Qué hace Geo Homes

Convierte casas existentes en casas inteligentes en Naples, FL y el suroeste de Florida (SWFL). No hace falta construcción nueva. Instala:

- Cámaras de seguridad y timbres con cámara
- Interruptores y enchufes inteligentes (smart switches / plugs)
- Cerraduras inteligentes (smart door locks)
- Abridores de garaje inteligentes
- Persianas y cortinas motorizadas
- Termostatos inteligentes
- Sensores de agua/fugas, de movimiento, de puertas y ventanas
- Iluminación inteligente y escenas ("modo película", "modo vacaciones")
- Control por voz (Alexa, Google, Siri) y todo desde una app

## Público

- Dueños de casa en Naples, Bonita Springs, Marco Island y Fort Myers.
- Residentes de temporada (snowbirds) que dejan la casa sola meses: vigilancia remota, sensores de agua y control del clima.
- Familias ocupadas, personas mayores y sus hijos, dueños de alquileres (Airbnb).
- Comunidad hispana (en español) y mercado general (en inglés).

## Idiomas y publicación

- Cada video de texto se hace en español e inglés con el mismo diseño.
- Publicar la versión en inglés como publicación principal y la versión en español en otro horario del mismo día (o en una cuenta separada si se crea). No publicar dos videos casi idénticos seguidos en la misma cuenta.
- La versión en inglés es una adaptación natural, no traducción literal (ej.: "Sin construcción nueva" → "No new build").
- Publicación programada con Metricool (blogId 7108938, zona America/New_York): Instagram Reel + TikTok + Facebook Reel, publicación automática (EN 12:00, ES 18:00).

## Música

- El generador saca el video mudo; después se le pone una pista de la biblioteca con `python3 sistema/musica_video.py video.mp4 <id_pista> salida.mp4` (recorta, fundido final y volumen para redes).
- Cada idioma usa su propia pista, elegida según el tema. Anotar la pista en textos.txt ("Música: …" / "Music: …").
- Pistas disponibles:

| Español | Inglés | Usar para |
|---|---|---|
| es_tropical_alegre | en_upbeat_pop | Consejos, beneficios, ganchos positivos |
| es_cumbia_pop | en_funk_groove | Humor ligero, mitos y verdades, curiosidades |
| es_bachata_moderna | en_acoustic_warm | Comodidad, familia, llegar a casa, rutinas de noche |
| es_bossa_latina | en_chill_lofi | Seguridad, tranquilidad, ahorro, casa en calma |
| es_reggaeton_suave | en_tech_electronic | Tecnología, control por voz, "mira lo que hace tu casa" |
| es_tormenta_latina | en_storm_cinematic | Huracanes, tormentas, alertas, casa sola |
| es_salsa_ligera | — | Promos, celebraciones, antes y después |

- Ojo (2026-10-05): en la rama main del repo solo están los MP3 de es_bossa_latina, es_tormenta_latina, en_chill_lofi y en_storm_cinematic. Las demás pistas aparecen en biblioteca.json pero su MP3 no está subido, así que musica_video.py falla con ellas.
- Opcional: al subir se puede cambiar por un audio en tendencia de TikTok/Instagram.

## Portada

Cada versión lleva portada 1080×1920 (NNN_ES_portada.jpg / NNN_EN_portada.jpg): fotograma de la escena del gancho donde el texto se lee completo (o hecha con sistema/portada.py: título corto dentro de la zona segura 4:5 que Instagram muestra en la cuadrícula).

## Tono

Divertido pero profesional. Ganchos que reconocen una molestia cotidiana, humor ligero y cierre con una llamada a la acción clara. El lobo del logo puede aparecer como emoji 🐺.

## Reglas para los guiones

- Gancho de 8 palabras como máximo; que genere curiosidad o identificación.
- Duración total de 14 a 20 segundos, con 4 o 5 escenas.
- Máximo 4 puntos por lista, de 5 palabras o menos cada uno (también en inglés).
- No inventar precios, porcentajes de ahorro, garantías, marcas asociadas, reseñas ni testimonios.
- No afirmar que algo evita robos o daños; hablar de "ver", "avisar" y "controlar".
- Mensaje recurrente: "tu casa actual, sin construcción nueva".
- Cierre normal: "Escríbenos hoy" / "Message us today".

## Estructura estándar del guion (videos de texto)

Cinco escenas en este orden:

| # | Tipo | Contenido | Duración |
|---|---|---|---|
| 1 | hook | Pregunta o frase del gancho | 2.8 s |
| 2 | text | Con kicker ("Naples, FL" o el tipo de video, ej. "Mito vs. realidad") y la promesa corta | 2.6–2.8 s |
| 3 | list | Título + 4 puntos | 5.0 s |
| 4 | text | Sin kicker: "Tu casa actual. Sin construcción nueva." / "Your current home. No new build." (u otra frase de cierre corta) | 2.6 s |
| 5 | cta | Frase + sub: "Smart Homes · Naples, FL" + botón | 3.8 s (4.0 s con teléfono) |

- Las palabras entre \*asteriscos\* salen resaltadas en celeste; resaltar 1 a 3 palabras clave por frase.
- Total habitual: 17–17.4 s.

## Formato del archivo JSON

Campos: titulo, scenes, caption, tiktok_title (y opcional idioma, audio).

```json
{
  "titulo": "…",
  "scenes": [ … ],
  "caption": "…",
  "tiktok_title": "…"
}
```

## Caption

- Pregunta del gancho + emoji.
- 1–3 frases explicando la solución (qué ve/avisa/controla el cliente).
- Mencionar "tu casa actual en Naples, sin construcción nueva".
- Cierre con 🐺🏠.
- Si el video lleva teléfono: línea aparte "📲 Envíanos un texto al (239) 204-6336" / "📲 Text us at (239) 204-6336".
- Hashtags al final (8–10): siempre #Naples #NaplesFL #SmartHome #SWFL #GeoHomes; en español añadir #CasaInteligente #Domotica; luego 2–3 del tema (ej. #VideoDoorbell #HomeSecurity, #MitoOVerdad, #HurricaneSeason, #NaplesFlorida, #SmartHomeTech).

## tiktok_title

Una línea: el gancho + un complemento corto + un emoji.

## textos.txt (en la carpeta del video del repo)

Encabezado "VIDEO NNN - Tema", línea "Pilar: … · Teléfono: Sí/No", y por cada idioma: música, título TikTok, caption y hashtags.

## Nombres de archivo

- Project: guiones/NNN_tema_corto.json (español) y guiones/NNN_tema_corto_en.json (inglés).
- Repo: carpeta AAAA-MM/AAAA-MM-DD_NNN_tema-corto/. Copia de los guiones en contenido/guiones/.
- NNN = número del video del registro, con tres dígitos.

## Sistema de video (videos de texto)

- sistema/generar_video.py genera el video vertical 1080×1920 a 30 fps: `python3 generar_video.py guion.json salida.mp4`.
- Estilo: fondo azul marino con red de nodos animada, texto Poppins que aparece palabra por palabra, acento celeste, barra de progreso arriba, logo como marca de agua (menos en el cierre) y tarjeta blanca con logo y botón en la escena cta.
- El logo está guardado en sistema/logo_base64.txt; hay que decodificarlo a logo.png junto al script antes de generar. Alternativa equivalente: pegar assets/logo_navy.png del repo sobre fondo blanco y guardarlo como logo.png (así se hicieron el 005 y del 008 al 012). Copia del generador y logo.png ya en sistema/ del repo.
- Fuente Poppins: si no está instalada y las CDN están bloqueadas, sale del paquete npm @expo-google-fonts/poppins (npm pack) → copiar Poppins_700Bold.ttf y Poppins_500Medium.ttf a /usr/share/fonts/truetype/google-fonts/ como Poppins-Bold.ttf y Poppins-Medium.ttf.
- Ojo con los asteriscos: si una palabra resaltada va antes de un signo, el signo va dentro ("*casa?*", no "*casa*?"), o se ve el asterisco.
- Después: música (musica_video.py) y portadas.

## Videos especiales con IA

Además de los videos de texto, a veces se hace un video generado con IA (Higgsfield / Kling) subiendo un JSON a escenas/pendientes/ del repo. Ejemplos: 002 "modo ausente" y 004 "desde la luna" (astronauta que le pide a su asistente "Muéstrame mi casa" y se enciende una luz en Naples). Hasta ahora solo en español. Mismas reglas de caption, sin inventar datos.

## Teléfono (solo mensajes de texto)

- Número: (239) 204-6336. El cliente prefiere que le escriban por texto, no que llamen.
- Aparece al azar en más o menos 1 de cada 3 videos, nunca en todos. Se decide al azar una vez por día y aplica igual a las dos versiones (español e inglés).
- Cuando aparece: en la escena "cta" poner "phone": "(239) 204-6336", el botón "Envíanos un texto" / "Text us today" y duración 4.0 s. En el caption, añadir "📲 Envíanos un texto al (239) 204-6336" / "📲 Text us at (239) 204-6336".
- Nunca decir "llámanos" ni "call us".
- Revisar el registro: evitar que salga muchos días seguidos (006 y 007 salieron con teléfono; 008 a 012 sin teléfono; 013 con teléfono).

## Pilares (rotar en este orden)

1. Molestia diaria → solución (luces, garaje abierto, llaves perdidas)
2. Seguridad y tranquilidad (cámaras, timbre, cerraduras, paquetes)
3. Florida y temporada (huracanes, humedad, casa vacía en verano, calor y persianas)
4. Mito o pregunta frecuente ("¿necesito casa nueva?", "¿es complicado?", "¿funciona sin wifi?")
5. Escenas y estilo de vida (modo película, modo vacaciones, despertar con persianas)

El próximo video de texto toca el pilar 5 (Escenas y estilo de vida).

## Banco de temas

- ¿Dejaste el garaje abierto otra vez? (usado: 008)
- Tu casa no tiene que ser nueva para ser inteligente (usado: 011)
- Abre la puerta sin buscar las llaves (usado: 013)
- Mira quién toca el timbre desde cualquier lugar (usado: 009)
- Snowbirds: vigila tu casa de Naples desde el norte (usado: 014)
- Un sensor de agua te avisa antes de que sea tarde (usado: 010)
- Persianas que bajan solas cuando pega el sol (usado: 025)
- ¿Viene tormenta? Prepara tu casa desde el celular (usado: 020)
- Llega a casa y ya está fresca (usado: 015)
- "Modo película" con una sola frase (usado: 007)
- Paquetes en la puerta: ve quién los deja (usado: 003)
- Apaga todo al salir con un botón (usado: 017)
- Deja entrar al técnico sin estar en casa (usado: 028)
- Temporada de huracanes: revisa tu casa desde el celular (usado: 005)
- ¿Dejé la plancha / la luz prendida? Revísalo desde el trabajo (usado: 023)
- Tus papás mayores, más seguros e independientes (usado: 024)
- Airbnb: códigos de puerta para cada huésped (usado: 034)
- Despierta con luz natural: persianas automáticas (usado: 012)
- Luces que se prenden solas al anochecer (usado: 018)
- 5 cosas que puedes controlar con tu voz (parecido a 004) (usado: 037)
- Mito: "las casas inteligentes son solo para millonarios" (sin dar precios) (usado: 016)
- Antes y después: interruptor normal vs. inteligente (usado: 032)
- Modo vacaciones: tu casa parece habitada (parecido a 002) (usado: 022)
- Mascotas solas en casa: míralas y háblales (usado: 029)
- Cierra la puerta desde la cama (usado: 019)
- Un día en una casa inteligente en Naples (usado: 027)
- 3 señales de que tu casa necesita ser inteligente (usado: 036)
- ¿Te vas todo el verano? Tu casa te avisa (usado: 035)
- ¿Qué pasa si se va el internet? (explicar sin prometer) (usado: 021)
- Timbre con cámara: habla con el repartidor desde la oficina (parecido a 009)
- El garaje se cierra solo cuando te vas (parecido a 008)
- Empieza con un solo dispositivo (usado: 006)
- ¿Una app para cada aparato? Todo en una sola (usado: 026)
- ¿Cada noche recorres la casa apagando luces? Escena "Buenas noches" (usado: 038)
- ¿Un ruido afuera de madrugada? Revisa cámaras y luces desde la cama (usado: 039)
- ¿Vuelves a Florida esta temporada? Tu casa te recibe lista (usado: 040)
- ¿Una casa inteligente te espía? Privacidad: tú decides (usado: 041)
- ¿Vienen visitas esta noche? Escena "Visitas" con un toque (usado: 042)
- ¿Tropiezas de noche buscando la luz? Luces con sensor en el pasillo (usado: 043)
- ¿Alguien abrió la puerta del lanai? Sensores de puerta que avisan al celular (usado: 044)
- ¿Tu casa huele a humedad? Ve la humedad en la app y recibe avisos (usado: 045)
- ¿Solo tú puedes manejar tu casa? Acceso para toda la familia (usado: 046)
- ¿Hoy hay partido en casa? Escena "Partido" con un toque (usado: 047)
- ¿Todavía te agachas a prender el arbolito? Luces de Navidad con enchufe inteligente (usado: 048)
- ¿Llegas de noche y todo está oscuro? Entrada que te recibe con luz y sin llaves (usado: 049)
- ¿Por fin refresca en Florida? Tu casa se ajusta al frente frío (usado: 050)
- ¿Hay que romper paredes? Se instala en lo que ya tienes (usado: 051)
- ¿Hoy trabajas desde casa? Escena "Oficina" con un toque (usado: 052)
- ¿Bajas las persianas una por una? Todas con un toque (usado: 053)
- ¿Tu cámara te avisa por cada hoja? Avisos solo de lo importante (usado: 054)
- ¿Vienen los nietos estas fiestas? Casa lista para la familia (usado: 055)
- ¿Hay que estar pegado a la app? Se configura una vez y funciona sola (usado: 056)
- ¿Domingo sin prisa? Escena "Domingo" con un toque (usado: 057)
- ¿Tus hijos pierden la llave otra vez? Un código para cada uno (usado: 058)
- ¿Tus regalos se quedan en la puerta? Que los dejen en el garaje (usado: 059)
- ¿Te vas de crucero estas fiestas? Tu casa en tu celular desde el barco (usado: 060)
- ¿Tu casa va a parecer una nave? Se ve como tu casa, solo que más lista (usado: 061)
- ¿Hoy toca ejercicio en casa? Escena "Ejercicio" con un toque (usado: 062)
- ¿Otra vez el aire con la puerta abierta? Sensor de puerta que pausa el aire (usado: 063)
- ¿Abres la puerta sin saber quién es? Timbre con cámara: míralo y háblale sin abrir (usado: 064)
- ¿Día de playa? Sal sin pendientes: puerta, luces, cámaras y casa fresca al volver (usado: 065)
- Mito: ¿tu bocina ya hace tu casa inteligente? Le falta lo que se mueve (usado: 066)
- ¿Cena en casa esta noche? Escena "Cena" con un toque (usado: 067)
- ¿Otra vez perdiste el control del ventilador? Ventilador desde el celular, la voz o con horario (usado: 068)
- ¿Tu carro duerme afuera? Entrada vigilada: luz, aviso, video en vivo y grabación (usado: 069)
- ¿Ventanas abiertas por el fresco? Sensores de ventana que avisan si sales o te acuestas con una abierta (usado: 070)
- Mito: ¿vives en condo y crees que no se puede? Dentro de tu condo: luces, aire, persianas, puerta con código (usado: 071)
- ¿Hora de la siesta? Escena "Siesta" con un toque (usado: 072)
- ¿Otra vez la ropa olvidada en la lavadora? Enchufe inteligente que avisa al terminar el ciclo (usado: 073)
- ¿Sales de compras y la casa queda sola? Puerta, cámaras, luces y avisos mientras compras (usado: 074)
- ¿Noche fresca? Hoy toca lanai: luces, ventilador, música y persianas con un toque (usado: 075)
- Mito: ¿y si te mudas, pierdes todo? Muchos equipos se van contigo (usado: 076)
- ¿Un rato para leer en paz? Escena "Lectura" con un toque (usado: 077)
- ¿Llegas con las manos llenas? Garaje, luz y puerta te abren paso (usado: 078)
- ¿Quién abrió la puerta hoy? Historial de la cerradura: quién, a qué hora, con qué código, video (usado: 079)
- ¿Quién tiró tu basura anoche? Mapache en el patio: luz, cámara de noche, aviso con foto, hablarle (usado: 080)
- ¿Y si se va la luz? Apagón: cerradura con pilas y código, garaje a mano, persianas a batería, se reconectan (usado: 081)
- ¿Noche de juegos en familia? Escena "Juegos" con un toque (usado: 082)
- ¿El extractor del baño prendido todo el día? Interruptor inteligente que lo apaga solo (usado: 083)
- ¿Cajas de regalos en la acera? Entrada en vivo, aviso, luz y puerta desde el celular (usado: 084)
- ¿Ya se fue la visita? Después de las fiestas: borrar su código, aire, luces del cuarto y lanai (usado: 085)
- Mito: ¿tu casa solo entiende inglés? Control por voz en español o en los dos idiomas (usado: 086)
- ¿Hoy te toca cocinar? Escena "Cocina" con la voz, con las manos ocupadas (usado: 087)
- ¿Buscas la ropa a oscuras? Luz del clóset que se prende al abrir la puerta (usado: 088)
- ¿Los nietos abren todos los cajones? Sensor en el gabinete de las medicinas que avisa si lo abren (usado: 089)
- ¿Atrapado en el tráfico de temporada? Desde el celular: luz afuera, abrir a los niños, aire listo, cámaras (usado: 090)
- Mito: ¿hay que cambiar todos los bombillos? Se cambia el interruptor y tus lámparas se quedan (usado: 091)

## Registro de videos

| # | Tema | Tipo | Pilar | Teléfono | Música ES / EN | Fecha | Guion JSON en project |
|---|---|---|---|---|---|---|---|
| 001 | ¿Todavía apagas la luz a mano? | Texto ES/EN | Molestia diaria | No | — | 2026-09-26 | Sí |
| 002 | Modo ausente | Video IA, solo ES | Escenas y estilo de vida | No | — | 2026-09-26 | No aplica |
| 003 | ¿Tu paquete sigue en la puerta? | Texto ES/EN | Seguridad y tranquilidad | No | — | 2026-09-27 | Sí |
| 004 | "Muéstrame mi casa"… desde la luna | Video IA, solo ES | Escenas y estilo de vida (control por voz) | No | — | 2026-09-28 | No aplica |
| 005 | Temporada de huracanes: revisa tu casa desde el celular | Texto ES/EN | Florida y temporada | No | (ver textos.txt) | 2026-09-28 | Sí (guiones/005_huracanes.json y _en) |
| 006 | ¿Casa inteligente? Suena complicado… | Texto ES/EN | Mito o pregunta frecuente | Sí | es_cumbia_pop / en_funk_groove | 2026-09-29 | Sí |
| 007 | "Modo película" con una sola frase | Texto ES/EN | Escenas y estilo de vida | Sí | es_bachata_moderna / en_acoustic_warm | 2026-09-30 | No (captions en el repo) |
| 008 | ¿Dejaste el garaje abierto otra vez? | Texto ES/EN | Molestia diaria | No | es_tropical_alegre / en_upbeat_pop | 2026-10-01 | Sí |
| 009 | ¿Quién está tocando tu timbre? | Texto ES/EN | Seguridad y tranquilidad | No | es_bossa_latina / en_chill_lofi | Hecho 2026-10-03, se publica 2026-10-05 | Sí |
| 010 | ¿Una fuga de agua y tú fuera? (sensor de agua) | Texto ES/EN | Florida y temporada | No | es_tormenta_latina / en_storm_cinematic | Hecho 2026-10-04, se publica 2026-10-06 | Sí |
| 011 | ¿Necesitas una casa nueva para que sea inteligente? (mito) | Texto ES/EN | Mito o pregunta frecuente | No | es_bossa_latina / en_chill_lofi | Hecho 2026-10-05 (regenerado desde guion reescrito), se publica 2026-10-07 | Sí (contenido/guiones/011_casa_nueva.json y _en) |
| 012 | ¿Y si tus persianas te despertaran? (persianas automáticas) | Texto ES/EN | Escenas y estilo de vida | No | es_bossa_latina / en_chill_lofi | Hecho 2026-10-05, se publica 2026-10-08 | Sí (contenido/guiones/012_persianas_despertar.json y _en) |
| 013 | Abre la puerta sin buscar las llaves (cerradura inteligente) | Texto ES/EN | Molestia diaria | Sí | es_bachata_moderna / en_acoustic_warm | Hecho y programado 2026-10-10 (EN 12:00+, ES 18:00) | Sí (contenido/guiones/013_llaves_puerta.json y _en) |
| 014 | Snowbirds: vigila tu casa desde el norte | Texto ES/EN | Seguridad y tranquilidad | No | es_bossa_latina / en_chill_lofi | Hecho y programado 2026-10-11 (EN 12:00, ES 18:00) | Sí (contenido/guiones/014_snowbirds_casa.json y _en) |
| 015 | Llega a casa y ya está fresca (termostato y persianas) | Texto ES/EN | Florida y temporada | No | es_tropical_alegre / en_upbeat_pop | Hecho y programado 2026-10-12 (EN 12:00, ES 18:00) | Sí (contenido/guiones/015_casa_fresca.json y _en) |
| 016 | ¿Casa inteligente solo para ricos? (mito, sin precios) | Texto ES/EN | Mito o pregunta frecuente | No | es_cumbia_pop / en_funk_groove | Hecho y programado 2026-10-14 (EN 12:00, ES 18:00) | Sí (contenido/guiones/016_no_millonarios.json y _en) |
| 017 | Apaga todo al salir con un toque (escena "Salir") | Texto ES/EN | Escenas y estilo de vida | No | es_reggaeton_suave / en_tech_electronic | Hecho y programado 2026-10-17 (EN 12:00, ES 18:00) | Sí (contenido/guiones/017_apaga_todo.json y _en) |

| 018 | Luces que se prenden solas al anochecer | Texto ES/EN | Molestia diaria | Sí | es_bachata_moderna / en_acoustic_warm | Hecho y programado 2026-10-18 (EN 12:00, ES 18:00) | Sí (contenido/guiones/018_luces_anochecer.json y _en) |
| 019 | Cierra la puerta desde la cama (cerradura inteligente) | Texto ES/EN | Seguridad y tranquilidad | No | es_bossa_latina / en_chill_lofi | Hecho y programado 2026-10-19 (EN 12:00, ES 18:00) | Sí (contenido/guiones/019_puerta_cama.json y _en) |
| 020 | ¿Viene tormenta? Tu casa se encarga (preparar la casa desde el celular) | Texto ES/EN | Florida y temporada | No | es_tormenta_latina / en_storm_cinematic | Hecho y programado 2026-10-21 (EN 12:00, ES 18:00) | Sí (contenido/guiones/020_tormenta_casa.json y _en) |
| 021 | ¿Y si se va el internet? (pregunta frecuente, sin prometer) | Texto ES/EN | Mito o pregunta frecuente | Sí | es_cumbia_pop / en_funk_groove | Hecho y programado 2026-10-24 (EN 12:00, ES 18:00) | Sí (contenido/guiones/021_sin_internet.json y _en) |
| 022 | Modo vacaciones: tu casa parece habitada | Texto ES/EN | Escenas y estilo de vida | Sí | es_bossa_latina / en_chill_lofi | Hecho y programado 2026-10-25 (EN 12:00, ES 18:00) | Sí (contenido/guiones/022_modo_vacaciones.json y _en) |
| 023 | ¿Dejaste algo prendido? Revísalo desde el trabajo | Texto ES/EN | Molestia diaria | Sí | es_tropical_alegre / en_upbeat_pop | Hecho y programado 2026-10-26 (EN 12:00, ES 18:00) | Sí (contenido/guiones/023_algo_prendido.json y _en) |
| 024 | ¿Tus papás viven solos? (papás mayores: puerta, avisos, luces) | Texto ES/EN | Seguridad y tranquilidad | No | es_bachata_moderna / en_acoustic_warm | Hecho y programado 2026-10-27 (EN 12:00, ES 18:00) | Sí (contenido/guiones/024_papas_solos.json y _en) |
| 025 | Persianas que bajan solas cuando pega el sol | Texto ES/EN | Florida y temporada | No | es_tropical_alegre / en_upbeat_pop | Hecho y programado 2026-10-28 (EN 12:00, ES 18:00) | Sí (contenido/guiones/025_persianas_sol.json y _en) |
| 026 | ¿Una app para cada aparato? (todo en una sola app) | Texto ES/EN | Mito o pregunta frecuente | No | es_reggaeton_suave / en_tech_electronic | Hecho y programado 2026-10-29 (EN 12:00, ES 18:00) | Sí (contenido/guiones/026_una_app.json y _en) |
| 027 | Un día en una casa inteligente (rutina de mañana a noche) | Texto ES/EN | Escenas y estilo de vida | No | es_bachata_moderna / en_acoustic_warm | Hecho y programado 2026-10-30 (EN 12:00, ES 18:00) | Sí (contenido/guiones/027_un_dia.json y _en) |
| 028 | Deja entrar al técnico sin estar en casa (código temporal) | Texto ES/EN | Molestia diaria | No | es_tropical_alegre / en_upbeat_pop | Hecho y programado 2026-10-31 (EN 12:00, ES 18:00) | Sí (contenido/guiones/028_tecnico_sin_ti.json y _en) |
| 029 | Mascotas solas en casa: míralas y háblales (cámaras) | Texto ES/EN | Seguridad y tranquilidad | No | es_bossa_latina / en_chill_lofi | Hecho y programado 2026-11-01 (EN 12:00, ES 18:00) | Sí (contenido/guiones/029_mascotas_solas.json y _en) |

| 030 | ¿Cerraste las ventanas antes de la tormenta? (sensores de puertas y ventanas) | Texto ES/EN | Florida y temporada | No | es_tormenta_latina / en_storm_cinematic | Hecho y programado 2026-11-02 (EN 12:00, ES 18:00) | Sí (contenido/guiones/030_ventanas_tormenta.json y _en) |

| 031 | ¿Y si en casa no usan celular? (la app es solo una opción: interruptor, voz, código, horarios) | Texto ES/EN | Mito o pregunta frecuente | Sí | es_cumbia_pop / en_funk_groove | Hecho y programado 2026-11-03 (EN 12:00, ES 18:00) | Sí (contenido/guiones/031_sin_celular.json y _en) |

| 032 | Antes y después: tu interruptor (interruptor normal vs. inteligente) | Texto ES/EN | Escenas y estilo de vida | No | es_salsa_ligera / en_upbeat_pop | Hecho y programado 2026-11-04 (EN 12:00, ES 18:00) | Sí (contenido/guiones/032_antes_despues.json y _en) |

| 033 | ¿Quién movió el termostato otra vez? (termostato inteligente: horarios, celular, voz) | Texto ES/EN | Molestia diaria | Sí | es_cumbia_pop / en_funk_groove | Hecho y programado 2026-11-05 (EN 12:00, ES 18:00) | Sí (contenido/guiones/033_guerra_termostato.json y _en) |

| 034 | ¿Aún le das llaves a tus huéspedes? (cerradura inteligente en casas de alquiler: un código por huésped) | Texto ES/EN | Seguridad y tranquilidad | No | es_bossa_latina / en_chill_lofi | Hecho y programado 2026-11-06 (EN 12:00, ES 18:00) | Sí (contenido/guiones/034_codigos_huespedes.json y _en) |

| 035 | ¿Te vas todo el verano? (casa vacía en verano: cámaras, fugas, clima, luces) | Texto ES/EN | Florida y temporada | Sí | es_tropical_alegre / en_upbeat_pop | Hecho y programado 2026-11-07 (EN 12:00, ES 18:00) | Sí (contenido/guiones/035_verano_vacia.json y _en) |

| 036 | ¿Tu casa ya pide ayuda? (3 señales: luces a mano, llaves, dudar si cerraste, no ver quién toca) | Texto ES/EN | Mito o pregunta frecuente | No | es_cumbia_pop / en_funk_groove | Hecho y programado 2026-11-08 (EN 12:00, ES 18:00) | Sí (contenido/guiones/036_senales_inteligente.json y _en) |

| 037 | ¿Y si tu casa te hiciera caso? (control por voz: luces, persianas, aire, escenas) | Texto ES/EN | Escenas y estilo de vida | Sí | es_reggaeton_suave / en_tech_electronic | Hecho y programado 2026-11-09 (EN 12:00, ES 18:00) | Sí (contenido/guiones/037_control_voz.json y _en) |

| 038 | ¿Cada noche recorres la casa apagando luces? (escena "Buenas noches": luces, puerta, persianas, aire) | Texto ES/EN | Molestia diaria | No | es_bachata_moderna / en_acoustic_warm | Hecho y programado 2026-11-10 (EN 12:00, ES 18:00) | Sí (contenido/guiones/038_ronda_noche.json y _en) |

| 039 | ¿Un ruido afuera de madrugada? (cámaras, luces de afuera, puerta y timbre desde la cama) | Texto ES/EN | Seguridad y tranquilidad | No | es_bossa_latina / en_chill_lofi | Hecho y programado 2026-11-11 (EN 12:00, ES 18:00) | Sí (contenido/guiones/039_ruido_noche.json y _en) |

| 040 | ¿Vuelves a Florida esta temporada? (regreso de snowbirds: cámaras, enfriar la casa, persianas y luces antes de llegar) | Texto ES/EN | Florida y temporada | No | es_tropical_alegre / en_acoustic_warm | Hecho y programado 2026-11-12 (EN 12:00, ES 18:00) | Sí (contenido/guiones/040_regreso_temporada.json y _en) |

| 041 | ¿Una casa inteligente te espía? (privacidad: cámaras solo afuera, pausar las de adentro, quién tiene acceso, qué te avisa) | Texto ES/EN | Mito o pregunta frecuente | No | es_cumbia_pop / en_funk_groove | Hecho y programado 2026-11-13 (EN 12:00, ES 18:00) | Sí (contenido/guiones/041_casa_espia.json y _en) |

| 042 | ¿Vienen visitas esta noche? (escena "Visitas": luces del lanai, aire, persianas abiertas, puerta con código) | Texto ES/EN | Escenas y estilo de vida | No | es_bachata_moderna / en_acoustic_warm | Hecho y programado 2026-11-14 (EN 12:00, ES 18:00) | Sí (contenido/guiones/042_visitas_noche.json y _en) |

| 043 | ¿Tropiezas de noche buscando la luz? (luces con sensor de movimiento: pasillo al caminar, luz suave de noche, baño sin deslumbrar, se apagan solas) | Texto ES/EN | Molestia diaria | No | es_tropical_alegre / en_upbeat_pop | Hecho y programado 2026-11-15 (EN 12:00, ES 18:00) | Sí (contenido/guiones/043_luz_pasillo.json y _en) |

| 044 | ¿Alguien abrió la puerta del lanai? (sensores de puerta: aviso al abrirse, ver la cámara, puertas/ventanas/portón, avisos con horario) | Texto ES/EN | Seguridad y tranquilidad | No | es_bossa_latina / en_chill_lofi | Hecho y programado 2026-11-16 (EN 12:00, ES 18:00) | Sí (contenido/guiones/044_puerta_lanai.json y _en) |

| 045 | ¿Tu casa huele a humedad? (humedad en Florida: ver la humedad en la app, aviso si sube, aire con horario, todo desde el celular) | Texto ES/EN | Florida y temporada | Sí | es_bachata_moderna / en_acoustic_warm | Hecho y programado 2026-11-17 (EN 12:00, ES 18:00) | Sí (contenido/guiones/045_humedad_casa.json y _en) |

| 046 | ¿Solo tú puedes manejar tu casa? (acceso para toda la familia: cada uno con su acceso, su código de puerta, avisos si quiere, permisos que tú das) | Texto ES/EN | Mito o pregunta frecuente | No | es_cumbia_pop / en_funk_groove | Hecho y programado 2026-11-18 (EN 12:00, ES 18:00) | Sí (contenido/guiones/046_familia_acceso.json y _en) |

| 047 | ¿Hoy hay partido en casa? (escena "Partido": persianas sin reflejo, luces bajas en la sala, aire más fresco, lanai iluminado) | Texto ES/EN | Escenas y estilo de vida | No | es_salsa_ligera / en_upbeat_pop | Hecho y programado 2026-11-19 (EN 12:00, ES 18:00) | Sí (contenido/guiones/047_dia_partido.json y _en) |

| 048 | ¿Todavía te agachas a prender el arbolito? (enchufes inteligentes para las luces de Navidad: se prenden al anochecer, se apagan a medianoche, desde el celular, con la voz) | Texto ES/EN | Molestia diaria | No | es_tropical_alegre / en_acoustic_warm | Hecho y programado 2026-11-20 (EN 12:00, ES 18:00) | Sí (contenido/guiones/048_luces_navidad.json y _en) |

| 049 | ¿Llegas de noche y todo está oscuro? (entrada inteligente: luz al detectarte, ver la entrada en la cámara, abrir sin buscar llaves, se cierra sola al entrar) | Texto ES/EN | Seguridad y tranquilidad | No | es_bossa_latina / en_chill_lofi | Hecho y programado 2026-11-21 (EN 12:00, ES 18:00) | Sí (contenido/guiones/049_entrada_oscura.json y _en) |

| 050 | ¿Por fin refresca en Florida? (frente frío: aire con otro horario, persianas abiertas al sol, ventiladores desde la app, todo desde el celular) | Texto ES/EN | Florida y temporada | No | es_tropical_alegre / en_upbeat_pop | Hecho y programado 2026-11-22 (EN 12:00, ES 18:00) | Sí (contenido/guiones/050_frente_frio.json y _en) |

| 051 | ¿Hay que romper paredes? (mito: se instala en lo que ya tienes: interruptores en su lugar, cerradura en tu puerta, cámaras en tu fachada, persianas en tus ventanas) | Texto ES/EN | Mito o pregunta frecuente | No | es_cumbia_pop / en_funk_groove | Hecho y programado 2026-11-23 (EN 12:00, ES 18:00) | Sí (contenido/guiones/051_romper_paredes.json y _en) |

| 052 | ¿Hoy trabajas desde casa? (escena "Oficina": luz clara en el escritorio, persianas a media altura, timbre en tu celular, aire a tu gusto) | Texto ES/EN | Escenas y estilo de vida | No | es_reggaeton_suave / en_tech_electronic | Hecho y programado 2026-11-24 (EN 12:00, ES 18:00) | Sí (contenido/guiones/052_oficina_casa.json y _en) |

| 053 | ¿Bajas las persianas una por una? (persianas motorizadas: todas con un toque, solas por horario, con tu voz, desde el sofá) | Texto ES/EN | Molestia diaria | No | es_tropical_alegre / en_upbeat_pop | Hecho y programado 2026-11-25 (EN 12:00, ES 18:00) | Sí (contenido/guiones/053_persianas_una.json y _en) |

| 054 | ¿Tu cámara te avisa por cada hoja? (avisos de cámaras: zonas que tú marcas, personas y no hojas, silencio si estás en casa, video al instante) | Texto ES/EN | Seguridad y tranquilidad | No | es_bossa_latina / en_chill_lofi | Hecho y programado 2026-11-26 (EN 12:00, ES 18:00) | Sí (contenido/guiones/054_avisos_camara.json y _en) |

| 055 | ¿Vienen los nietos estas fiestas? (temporada de fiestas: aviso si abren el lanai, luces suaves de noche, código para tus hijos, el patio en tu celular) | Texto ES/EN | Florida y temporada | Sí | es_bachata_moderna / en_acoustic_warm | Hecho y programado 2026-11-27 (EN 12:00, ES 18:00) | Sí (contenido/guiones/055_nietos_fiestas.json y _en) |

| 056 | ¿Hay que estar pegado a la app? (mito: se configura una vez y funciona sola: horarios que se repiten, escenas con un toque, sensores que actúan solos, avisos solo si importa) | Texto ES/EN | Mito o pregunta frecuente | No | es_cumbia_pop / en_funk_groove | Hecho y programado 2026-11-28 (EN 12:00, ES 18:00) | Sí (contenido/guiones/056_pegado_app.json y _en) |

| 057 | ¿Domingo sin prisa? (escena "Domingo": persianas abren más tarde, la cafetera se prende, luz suave en la sala, aire a tu gusto) | Texto ES/EN | Escenas y estilo de vida | Sí | es_bachata_moderna / en_acoustic_warm | Hecho y programado 2026-11-29 (EN 12:00, ES 18:00) | Sí (contenido/guiones/057_domingo_calma.json y _en) |

| 058 | ¿Tus hijos pierden la llave otra vez? (cerradura inteligente para los hijos: un código para cada uno, aviso cuando llegan, ver la entrada en vivo, se cierra sola) | Texto ES/EN | Molestia diaria | Sí | es_tropical_alegre / en_upbeat_pop | Hecho y programado 2026-11-30 (EN 12:00, ES 18:00) | Sí (contenido/guiones/058_llave_hijos.json y _en) |

| 059 | ¿Tus regalos se quedan en la puerta? (paquetes de las fiestas: aviso cuando llega, ver al repartidor en vivo, abrir el garaje desde lejos, cerrarlo con un toque) | Texto ES/EN | Seguridad y tranquilidad | No | es_bossa_latina / en_chill_lofi | Hecho y programado 2026-12-01 (EN 12:00, ES 18:00) | Sí (contenido/guiones/059_regalos_garaje.json y _en) |

| 060 | ¿Te vas de crucero estas fiestas? (viaje en las fiestas: ver las cámaras, aviso si hay agua, luces con horario, revisar la puerta desde el barco) | Texto ES/EN | Florida y temporada | No | es_tropical_alegre / en_upbeat_pop | Hecho y programado 2026-12-02 (EN 12:00, ES 18:00) | Sí (contenido/guiones/060_crucero_fiestas.json y _en) |

| 061 | ¿Tu casa va a parecer una nave? (mito: casi ni se nota: interruptores de diseño limpio, sensores pequeños y discretos, cámaras que combinan, persianas que lucen igual) | Texto ES/EN | Mito o pregunta frecuente | No | es_cumbia_pop / en_funk_groove | Hecho y programado 2026-12-03 (EN 12:00, ES 18:00) | Sí (contenido/guiones/061_casa_nave.json y _en) |

| 062 | ¿Hoy toca ejercicio en casa? (escena "Ejercicio": aire más fresco, ventilador encendido, luz clara y brillante, tu música en la sala) | Texto ES/EN | Escenas y estilo de vida | Sí | es_reggaeton_suave / en_upbeat_pop | Hecho y programado 2026-12-04 (EN 12:00, ES 18:00) | Sí (contenido/guiones/062_ejercicio_casa.json y _en) |

| 063 | ¿Otra vez el aire con la puerta abierta? (sensor de puerta + termostato: el aire se pausa solo, aviso al celular, ves qué puerta fue, vuelve al cerrarla) | Texto ES/EN | Molestia diaria | No | es_tropical_alegre / en_funk_groove | Hecho y programado 2026-12-05 (EN 12:00, ES 18:00) | Sí (contenido/guiones/063_puerta_aire.json y _en) |

| 064 | ¿Abres la puerta sin saber quién es? (timbre con cámara: ves quién toca, le hablas sin abrir, desde cualquier cuarto, o desde el trabajo) | Texto ES/EN | Seguridad y tranquilidad | Sí | es_bossa_latina / en_chill_lofi | Hecho y programado 2026-12-06 (EN 12:00, ES 18:00) | Sí (contenido/guiones/064_timbre_sin_abrir.json y _en) |

| 065 | ¿Día de playa? Sal sin pendientes (día de playa: cierras la puerta, apagas las luces, ves las cámaras, fresca al volver, todo con un toque) | Texto ES/EN | Florida y temporada | Sí | es_tropical_alegre / en_upbeat_pop | Hecho y programado 2026-12-07 (EN 12:00, ES 18:00) | Sí (contenido/guiones/065_dia_playa.json y _en) |

| 066 | ¿Tu bocina ya hace tu casa inteligente? (mito: la bocina escucha pero sola no mueve nada; le faltan luces que obedecen, puerta que se cierra, persianas que bajan, aire que se ajusta) | Texto ES/EN | Mito o pregunta frecuente | No | es_cumbia_pop / en_funk_groove | Hecho y programado 2026-12-08 (EN 12:00, ES 18:00) | Sí (contenido/guiones/066_bocina_casa.json y _en) |

| 067 | ¿Cena en casa esta noche? (escena "Cena": luz cálida en el comedor, persianas al atardecer, música suave de fondo, aire a tu gusto) | Texto ES/EN | Escenas y estilo de vida | No | es_bachata_moderna / en_acoustic_warm | Hecho y programado 2026-12-09 (EN 12:00, ES 18:00) | Sí (contenido/guiones/067_cena_casa.json y _en) |

| 068 | ¿Otra vez perdiste el control del ventilador? (ventilador de techo con interruptor inteligente: desde tu celular, con tu voz, con horario fijo, desde la pared) | Texto ES/EN | Molestia diaria | Sí | es_tropical_alegre / en_upbeat_pop | Hecho y programado 2026-12-10 (EN 12:00, ES 18:00) | Sí (contenido/guiones/068_control_ventilador.json y _en) |

| 069 | ¿Tu carro duerme afuera? (entrada vigilada: luz si alguien se acerca, aviso a tu celular, video en vivo, revisa lo que pasó) | Texto ES/EN | Seguridad y tranquilidad | Sí | es_bossa_latina / en_chill_lofi | Hecho y programado 2026-12-11 (EN 12:00, ES 18:00) | Sí (contenido/guiones/069_carro_afuera.json y _en) |

| 070 | ¿Ventanas abiertas por el fresco? (sensores de ventana en el invierno de Florida: ves cuáles están abiertas, aviso si sales, aviso al dormir, todo desde tu celular) | Texto ES/EN | Florida y temporada | Sí | es_tropical_alegre / en_upbeat_pop | Hecho y programado 2026-12-12 (EN 12:00, ES 18:00) | Sí (contenido/guiones/070_ventanas_fresco.json y _en) |

| 071 | ¿Vives en condo? (mito: no hace falta una casa grande; dentro de tu condo: luces desde el celular, aire con horario, persianas que bajan solas, puerta con código) | Texto ES/EN | Mito o pregunta frecuente | No | es_cumbia_pop / en_funk_groove | Hecho y programado 2026-12-13 (EN 12:00, ES 18:00) | Sí (contenido/guiones/071_condo_inteligente.json y _en) |

| 072 | ¿Hora de la siesta? (escena "Siesta": persianas abajo, luces apagadas, aire más fresco, ventilador suave, todo con un toque) | Texto ES/EN | Escenas y estilo de vida | No | es_bossa_latina / en_acoustic_warm | Hecho y programado 2026-12-14 (EN 12:00, ES 18:00) | Sí (contenido/guiones/072_siesta_casa.json y _en) |

| 073 | ¿Otra vez la ropa olvidada en la lavadora? (enchufe inteligente que nota el fin del ciclo: aviso a tu celular, la bocina te lo dice, recordatorio si se olvida, aviso a toda la familia) | Texto ES/EN | Molestia diaria | Sí | es_tropical_alegre / en_upbeat_pop | Hecho y programado 2026-12-15 (EN 12:00, ES 18:00) | Sí (contenido/guiones/073_lavadora_aviso.json y _en) |

| 074 | ¿Sales de compras y la casa queda sola? (compras navideñas con la casa sola: la puerta se cierra sola, cámaras en tu celular, luces al anochecer, aviso si algo se abre) | Texto ES/EN | Seguridad y tranquilidad | No | es_bossa_latina / en_chill_lofi | Hecho y programado 2026-12-16 (EN 12:00, ES 18:00) | Sí (contenido/guiones/074_compras_casa_sola.json y _en) |

| 075 | ¿Noche fresca? Hoy toca lanai (noches de invierno en el lanai con un toque: luces cálidas afuera, ventilador suave, tu música de fondo, persianas para privacidad) | Texto ES/EN | Florida y temporada | No | es_bachata_moderna / en_acoustic_warm | Hecho y programado 2026-12-17 (EN 12:00, ES 18:00) | Sí (contenido/guiones/075_noche_lanai.json y _en) |

| 076 | ¿Y si te mudas? ¿Pierdes todo? (mito: muchos equipos se van contigo: enchufes y bocinas, cámaras; los interruptores pueden quedarse; borras tus códigos y accesos) | Texto ES/EN | Mito o pregunta frecuente | Sí | es_cumbia_pop / en_funk_groove | Hecho y programado 2026-12-18 (EN 12:00, ES 18:00) | Sí (contenido/guiones/076_si_te_mudas.json y _en) |

| 077 | ¿Un rato para leer en paz? (escena "Lectura": luz cálida al sillón, persianas a media altura, la tele se apaga, aire a tu gusto) | Texto ES/EN | Escenas y estilo de vida | No | es_bossa_latina / en_acoustic_warm | Hecho y programado 2026-12-19 (EN 12:00, ES 18:00) | Sí (contenido/guiones/077_lectura_casa.json y _en) |

| 078 | ¿Llegas con las manos llenas? (llegar con bolsas: el garaje se abre, la luz te recibe, abres sin buscar llaves, se cierra sola después) | Texto ES/EN | Molestia diaria | No | es_tropical_alegre / en_upbeat_pop | Hecho y programado 2026-12-20 (EN 12:00, ES 18:00) | Sí (contenido/guiones/078_manos_llenas.json y _en) |

| 079 | ¿Quién abrió la puerta hoy? (historial de la cerradura: quién abrió la puerta, a qué hora entró, con qué código, video de la entrada) | Texto ES/EN | Seguridad y tranquilidad | No | es_bossa_latina / en_chill_lofi | Hecho y programado 2026-12-21 (EN 12:00, ES 18:00) | Sí (contenido/guiones/079_quien_entro.json y _en) |

| 080 | ¿Quién tiró tu basura anoche? (patio de noche en Florida, mapache: luz que se prende sola, cámara que ve de noche, aviso con foto, hablar por la cámara) | Texto ES/EN | Florida y temporada | No | es_cumbia_pop / en_funk_groove | Hecho y programado 2026-12-22 (EN 12:00, ES 18:00) | Sí (contenido/guiones/080_patio_noche.json y _en) |

| 081 | ¿Y si se va la luz? (pregunta frecuente, apagón: la cerradura usa pilas y el código sigue abriendo, el garaje se abre a mano, las persianas a batería se mueven, los equipos se reconectan) | Texto ES/EN | Mito o pregunta frecuente | Sí | es_tropical_alegre / en_upbeat_pop | Hecho y programado 2026-12-23 (EN 12:00, ES 18:00) | Sí (contenido/guiones/081_se_va_luz.json y _en) |

| 082 | ¿Noche de juegos en familia? (escena "Juegos": luz clara en la mesa, música bajita de fondo, la tele se apaga, aire fresco para todos) | Texto ES/EN | Escenas y estilo de vida | Sí | es_salsa_ligera / en_funk_groove | Hecho y programado 2026-12-24 (EN 12:00, ES 18:00) | Sí (contenido/guiones/082_noche_juegos.json y _en) |

| 083 | ¿El extractor del baño prendido todo el día? (interruptor inteligente para el extractor del baño: se apaga solo al rato, lo ves desde el celular, lo apagas sin levantarte, o con tu voz) | Texto ES/EN | Molestia diaria | Sí | es_tropical_alegre / en_upbeat_pop | Hecho y programado 2026-12-25 (EN 12:00, ES 18:00) | Sí (contenido/guiones/083_extractor_bano.json y _en) |

| 084 | ¿Cajas de regalos en la acera? (cajas de Navidad en la acera: ves tu entrada en vivo, aviso si alguien se acerca, luz que se prende sola, cierras desde el celular) | Texto ES/EN | Seguridad y tranquilidad | Sí | es_bossa_latina / en_chill_lofi | Hecho y programado 2026-12-26 (EN 12:00, ES 18:00) | Sí (contenido/guiones/084_cajas_acera.json y _en) |

| 085 | ¿Ya se fue la visita? (después de las fiestas, desde el sofá: borras su código, el aire a tu gusto, luces del cuarto apagadas, ves si el lanai cerró) | Texto ES/EN | Florida y temporada | No | es_bachata_moderna / en_acoustic_warm | Hecho y programado 2026-12-27 (EN 12:00, ES 18:00) | Sí (contenido/guiones/085_visita_fiestas.json y _en) |

| 086 | ¿Tu casa solo entiende inglés? (mito, control por voz en español; en inglés, casa con dos idiomas: apaga las luces, baja las persianas, pon el aire en 74, buenas noches) | Texto ES/EN | Mito o pregunta frecuente | No | es_cumbia_pop / en_funk_groove | Hecho y programado 2026-12-28 (EN 12:00, ES 18:00) | Sí (contenido/guiones/086_habla_espanol.json y _en) |

| 087 | ¿Hoy te toca cocinar? (escena "Cocina" con la voz: luz clara en la encimera, tu música en la cocina, aire un poco más fresco, el timbre en la bocina) | Texto ES/EN | Escenas y estilo de vida | Sí | es_salsa_ligera / en_upbeat_pop | Hecho y programado 2026-12-29 (EN 12:00, ES 18:00) | Sí (contenido/guiones/087_escena_cocina.json y _en) |

| 088 | ¿Buscas la ropa a oscuras? (luz del clóset: se prende al abrir, se apaga al cerrar, más suave de madrugada, la ves en tu celular) | Texto ES/EN | Molestia diaria | No | es_tropical_alegre / en_acoustic_warm | Hecho y programado 2026-12-30 (EN 12:00, ES 18:00) | Sí (contenido/guiones/088_closet_luz.json y _en) |

| 089 | ¿Los nietos abren todos los cajones? (sensor en el gabinete de las medicinas: aviso si lo abren, solo en tus horarios, la bocina te avisa, ves cuándo se abrió) | Texto ES/EN | Seguridad y tranquilidad | No | es_bossa_latina / en_chill_lofi | Hecho y programado 2026-12-31 (EN 12:00, ES 18:00) | Sí (contenido/guiones/089_gabinete_aviso.json y _en) |

| 090 | ¿Atrapado en el tráfico de temporada? (temporada alta en Florida, desde tu celular: prendes la luz afuera, les abres a los niños, aire listo al llegar, miras tus cámaras) | Texto ES/EN | Florida y temporada | No | es_tropical_alegre / en_upbeat_pop | Hecho y programado 2027-01-01 (EN 12:00, ES 18:00) | Sí (contenido/guiones/090_trafico_temporada.json y _en) |

| 091 | ¿Hay que cambiar todos los bombillos? (mito: se cambia el interruptor, no los bombillos: tus lámparas se quedan, prendes desde el celular, con tu voz, la pared sigue funcionando) | Texto ES/EN | Mito o pregunta frecuente | Sí | es_cumbia_pop / en_funk_groove | Hecho y programado 2027-01-02 (EN 12:00, ES 18:00) | Sí (contenido/guiones/091_cambiar_bombillos.json y _en) |

Siguiente número: 092.

## Series de familias (episodios con historia)

- Se hacen con la skill geohomes-series-familias ("usemos la familia 1"). Todo vive en familias/ del repo; la biblia.json de cada familia manda (personajes, ropa, casa, aparatos en su lugar, reglas de guion, narradora y música).
- Familia 1 · Daniel, Mariana y Floyd — español — serie "Casa que te entiende" — familias/familia_1/.
- Familia 2 · Emma, Lily y Biscuit — inglés — serie "Home, Simplified" — familias/familia_2/.
- Episodios hechos (en episodios/hechos/): ES 001 Llegar a casa, ES 002 Alguien en la entrada, ES 003 Llega Daniel (v2); EN 001 Lily gets home (v2).
- Reglas clave: orden causa → aviso → reacción → orden → acción de la casa → resultado; una sola hora del día; la casa es la protagonista; sin marcas ni diálogos (textos en pantalla); narradora solo al final; 20–30 s. Mostrar la tabla de planos y esperar aprobación antes de generar. Marcar el contenido como IA al publicar.

## Pendientes

- Guardar en el project el guion JSON de 007 si se quiere poder regenerar (el video y los captions ya están en el repo). El de 005 ya está guardado.
- 009 y 010: resueltos el 2026-10-04 por la noche. Se regeneraron desde sus guiones, se subieron al repo (2026-10/2026-10-03_009_timbre-camara/ y 2026-10/2026-10-04_010_sensor-agua/) y se programaron en Metricool con publicación automática: 009 el lunes 2026-10-05 y 010 el martes 2026-10-06 (EN 12:00, ES 18:00).
- 011: resuelto el 2026-10-05. Como el guion original no estaba en el repo, se reescribió (contenido/guiones/011_casa_nueva*.json), se regeneró, se subió a 2026-10/2026-10-05_011_casa-nueva/ y se programó para el miércoles 2026-10-07 (EN 12:00, ES 18:00). Si el project tiene otros guiones 011, los del repo son los publicados.
- 012 (2026-10-05): subido a 2026-10/2026-10-05_012_persianas-despertar/ y programado el jueves 2026-10-08 (EN 12:00, ES 18:00). El siguiente día libre en Metricool es el viernes 2026-10-09.
- La tarea programada "Video diario Geo Homes" no podía hacer push al repo (falló el 03, el 04 y el 05). El 2026-10-05 una sesión de Claude Code sí pudo hacer push a main. Solución: añadir presidents-geohomes/GeoHomesVideos a los repositorios de esa tarea en su configuración. El repo cambió de nombre (antes geohomesvideos), así que si la tarea tenía el nombre viejo hay que volver a añadirlo.
- Subir a musica/biblioteca/ los MP3 que faltan (ver sección Música).
