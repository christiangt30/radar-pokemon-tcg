# Radar Pokémon TCG

Mapa interactivo con las League Cups y League Challenges de Pokémon TCG en España.

- `index.html`: la web (mapa, filtros, radio de búsqueda y lista de torneos).
- `events.json`: los torneos. Fuente: pokedata.ovh, que recoge los datos del localizador oficial de Play! Pokémon.
- `municipios.json`: los ~8.000 municipios de España con sus coordenadas, para el buscador de "Cerca de ti". Fuente: github.com/antonrodin/municipios.
- `tiendas.json`: enlaces de cada tienda: grupo de WhatsApp (`whatsapp`) e inscripción (`registro`). Si una tienda no tiene enlace, ese botón no aparece en su tarjeta.

## Publicar con GitHub Pages

En el repositorio: **Settings → Pages → Build and deployment**, elige la rama `main` y la carpeta `/ (root)`, y guarda. La web queda en `https://<tu-usuario>.github.io/radar-pokemon-tcg/`.

Web de fans, sin relación oficial con Nintendo, The Pokémon Company ni Play! Pokémon.

Desarrollado por Christian Gutiérrez.

## Actualización automática

Dos veces al día (hacia las 6:17 y las 18:17 en invierno, una hora más en verano, hora de Madrid), la acción **Actualizar torneos** (`.github/workflows/actualizar-torneos.yml`) ejecuta `scripts/update_events.py`: descarga los Challenges y Cups de TCG de España desde pokedata.ovh, regenera `events.json` y, si hay cambios, los sube. Para lanzarla a mano: pestaña **Actions → Actualizar torneos → Run workflow**.
