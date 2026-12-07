# Verificación cruzada del despliegue
Revisor: ceomarin (autorrevisión)
Repositorio revisado: skillnest-qa-app (rama main)
Fecha: 2026-12-07
Se siguió únicamente: README.md

## Resultado por criterio
- VC-1 (clon limpio): PASA - git clone en una carpeta nueva; docker compose up -d --build construyó las dos imágenes desde cero sin archivos locales, y git status quedó limpio al terminar.
- VC-2 (configuración documentada): PASA - .env.example lista GEMINI_API_KEY y ENTORNO; el README explica cada una, su tipo y de dónde sale. Con .env copiado de .env.example, docker compose config --quiet terminó con código 0.
- VC-3 (arranque con un comando): PASA - docker compose up -d --build levantó api e interfaz; Compose esperó a que api estuviera sana antes de arrancar interfaz.
- VC-4 (servicios sanos y alcanzables): PASA - docker compose ps mostró api e interfaz en healthy; GET http://127.0.0.1:8000/salud respondió {"estado":"ok","modelo":"simulado","entorno":"desarrollo","clave":"sin clave"}, /docs respondió 200 y http://127.0.0.1:8080 sirvió la página con el botón Analizar.
- VC-5 (comportamiento verificable): PASA - la HU del README enviada a la interfaz respondió 200 con CA-1, CA-2 y CA-3; un texto de 5 caracteres respondió 422 con entrada_invalida; python verificar_stack.py cumplió 7 de 7 (18 de 18 casos).
- VC-6 (sin secretos y apagado limpio): PASA - python buscar_secretos.py dio 5 de 5 con copiloto-qa/api:0.2 y con copiloto-qa/interfaz:0.1; después de docker compose down no quedó ningún contenedor del proyecto.

## Hallazgos
- Hallazgo 1 (VC-4): el paso 3 del README se comprobó con curl y no en el navegador. La HU del README devolvió 200 con CA-1 a CA-3 y un texto corto devolvió 422.
  Decisión: aplazado - falta probar el botón en el navegador.
