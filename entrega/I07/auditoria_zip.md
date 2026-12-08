# I07 — Preparación de la auditoría de entrega

El ensayo de empaquetado se hizo sobre el commit `a2c24f0` de `main`.
El ZIP preliminar pesó 3.039.833 bytes. Se verificó su integridad,
la presencia del modelo de ACROBAT y de ambos manifiestos de Poetry,
la huella del modelo y la exclusión de carpetas auxiliares.
[Resultados del ensayo](verificacion-preliminar.json)

## Criterios para el ZIP final

- Identificar el commit que contiene el código y los resultados elegidos.
  Incorporar el informe PDF revisado con sus anexos y la declaración de
  uso de IA. El cuerpo del informe admite hasta 20 páginas, más anexos.
- Incluir los dos proyectos, sus manifiestos y lockfiles de Poetry, los
  modelos seleccionados, el registro de experimentos, los resultados
  necesarios para reproducir las conclusiones y los comandos de uso.
- Excluir entornos virtuales, cachés, carpetas de herramientas
  auxiliares y archivos temporales. El archivo debe quedar hasta 40 MB.
- Validar la integridad del ZIP, abrir el informe y probar los comandos
  de I06 desde una extracción limpia. Cotejar la huella del NPZ de
  entrega y conservar el nombre, tamaño y SHA-256 del ZIP que se suba.

## Ensayo repetible del código versionado

Desde el repositorio, con una ruta de salida nueva bajo `.CODEX/`:

```sh
mkdir -p .CODEX
git archive --format=zip --output=.CODEX/codigo-integrado.zip origin/main
python -m zipfile -t .CODEX/codigo-integrado.zip
```

El ensayo usa el contenido versionado del commit elegido. Para armar la
entrega final habrá que integrar el informe y los experimentos que
continúan en revisión, y volver a aplicar la auditoría al ZIP completo.
