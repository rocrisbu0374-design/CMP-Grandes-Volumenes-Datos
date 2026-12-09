# Evidencia 4 - Clase 4: repositorio GitHub (paso a paso)

**Entrega de Classroom:** URL al repositorio + captura auténtica del conflicto resuelto.  
**Criterios:** commits de ambos, una rama, un pull request integrado, conflicto resuelto.  
**Equipo:** Juan Roberto Lemus Millán y David Hernández Castañeda.  
**Fecha indicada en la consigna:** domingo 13 de diciembre de 2026, 23:59 h.

## Paso 0. Descomprimir el paquete

1. Extraer el ZIP en el equipo Windows.
2. Abrir la carpeta `CMP-Grandes-Volumenes-Datos`.
3. Confirmar que hay `README.md`, `.gitignore` y las carpetas `data`, `scripts`, `sql`, `notebooks`, `docs` y `evidencias`.
4. NO subir el ZIP como si fuera un único archivo. Se sube el contenido del directorio con sus carpetas.

## Paso 1. Crear repositorio (Juan Roberto)

1. Entrar en `https://github.com` con la cuenta personal.
2. `+` (menú superior) > **New repository**.
3. Nombre: `CMP-Grandes-Volumenes-Datos`.
4. Descripción: `Telemetría sintética CMP: limpieza GREP/AWK, análisis DuckDB y pandas; Evidencia 4 GitHub`.
5. Elegir Público si la entrega académica lo permite; si es Privado, conceder acceso al profesor.
6. **No** marcar **Add a README file** ni agregar `.gitignore` o licencia (el paquete ya incluye los dos primeros).
7. Click en **Create repository**.

## Paso 2. Subir los archivos y hacer el primer commit (Juan Roberto)

1. Si el repositorio está vacío, en la pantalla de **Quick setup** seleccionar el enlace **uploading an existing file**. Si ya existe un archivo en el repositorio, usar **Code > Add file > Upload files**.
2. Arrastrar el contenido de la carpeta extraída (archivos y subcarpetas; no subir el ZIP). GitHub acepta arrastrar carpetas.
3. Verificar las rutas `data/`, `scripts/`, `sql/`, `notebooks/`, `docs/`, `evidencias/`.
4. Escribir commit: `Incorpora dataset sintetico y evidencias CMP de clases 2 y 3`.
5. Confirmar en `main`. Revisar que el autor mostrado sea la cuenta de Juan Roberto.

## Paso 3. Invitar a David como colaborador

1. Entrar en **Settings > Collaborators > Add people**.
2. Buscar el usuario GitHub real de David Hernández Castañeda.
3. Enviar invitación y esperar a que David la acepte desde su cuenta.

## Paso 4. David crea una rama y un commit distinto

1. David abre el repositorio con **su propia sesión** de GitHub.
2. En **Code**, abrir el selector de ramas donde aparece `main`.
3. Escribir `documentacion-calidad-david` y seleccionar crear rama desde `main`.
4. Abrir `docs/criterios_de_calidad.md` y hacer clic en el icono de editar (lápiz).
5. Reemplazar únicamente la línea `**Regla de documentación: POR DEFINIR POR AMBOS INTEGRANTES.**` por:

   `**Regla de documentación: Documentar nulos y frecuencias negativas.**`

6. Elegir **Commit changes**, mensaje: `David documenta errores de campo y frecuencia`.
7. Verificar que el commit tenga como autor la cuenta GitHub de David y que la rama sea `documentacion-calidad-david`.

## Paso 5. Juan Roberto modifica exactamente la misma línea en main

1. Juan Roberto vuelve a iniciar sesión en GitHub con **su cuenta**, selecciona `main`.
2. Abre `docs/criterios_de_calidad.md` y edita la misma línea original, que todavía se verá como "POR DEFINIR":

   `**Regla de documentación: Documentar duplicados y formatos.**`

3. Guardar con **Commit changes** y mensaje: `Roberto incorpora criterio de duplicados y formatos`.
4. Comprobar que el commit quedó en `main` y que David sigue teniendo su cambio en la rama, no en main.

## Paso 6. Crear pull request y fotografiar el conflicto REAL (David)

1. David abre **Pull requests > New pull request**.
2. Establece **base: main** y **compare: documentacion-calidad-david**.
3. Título: `Documentar criterios de calidad de telemetria CMP`.
4. Descripción: `Se integran nulos, frecuencias negativas, duplicados y formatos. Conflicto controlado en docs/criterios_de_calidad.md para practica de Git.`
5. Click en **Create pull request**.
6. Como ambos editaron la misma línea desde ramas divergentes, normalmente aparecerá **This branch has conflicts that must be resolved** (conflicto de contenido). Si el estado tarda, recargar la página.
7. ANTES DE RESOLVER: realizar **Windows + Mayús + S** y capturar el aviso de conflicto y el número de PR. Guardar como `evidencias/01_conflicto_real.png`.

## Paso 7. Resolver el conflicto desde GitHub y fusionar

1. En el pull request, seleccionar **Resolve conflicts**.
2. Aparecerán marcadores parecidos a:

   ```text
   <<<<<<< documentacion-calidad-david
   **Regla de documentación: Documentar nulos y frecuencias negativas.**
   =======
   **Regla de documentación: Documentar duplicados y formatos.**
   >>>>>>> main
   ```

   El orden de las ramas entre `<<<<<<<` y `>>>>>>>` podría aparecer invertido. Los marcadores son una ilustración, NO la evidencia.

3. Reemplazar el bloque conflictivo completo por una única línea final consensuada:

   `**Regla de documentación: Documentar nulos, frecuencias negativas, duplicados y formatos.**`

4. Borrar totalmente los tres marcadores `<<<<<<<`, `=======` y `>>>>>>>`.
5. Click en **Mark as resolved > Commit merge**.
6. Volver al pull request, seleccionar **Merge pull request > Confirm merge**.
7. Verificar que aparezca el estado **Merged**. Capturar pantalla como `evidencias/02_pull_request_integrado.png`.
8. Verificar en **Commits** que figuran aportaciones firmadas desde la cuenta de David y desde la cuenta de Juan Roberto. Guardar captura opcional `evidencias/03_commits_ambos.png`.
9. Si desean documentar el resultado en el repo, subir ahora las capturas desde el sitio. Esa subida puede hacerla Juan Roberto mediante un nuevo commit.

## Paso 8. Preparar la entrega en Classroom

Pegar la **URL real**, no un enlace inventado:

```text
EQUIPO: [numero que asigne el maestro]
INTEGRANTES: Juan Roberto Lemus Millán y David Hernández Castañeda
EVIDENCIA 4. CLASE 4. REPOSITORIO EN GITHUB
LIGA: https://github.com/[usuario-real]/CMP-Grandes-Volumenes-Datos
PULL REQUEST INTEGRADO: https://github.com/[usuario-real]/CMP-Grandes-Volumenes-Datos/pull/[numero-real]
CAPTURA ADJUNTA: 01_conflicto_real.png
```

Agregar la captura en Classroom. Se recomienda adjuntar también la pantalla de la solicitud con estado **Merged**. El formato de nombre solicitado es `Equipo#_E4_Git`.

## Lista de control previa a entrega

- [ ] Los dos integrantes usan cuentas GitHub individuales.
- [ ] Hay un commit atribuible a cada integrante.
- [ ] Existe la rama `documentacion-calidad-david` o queda documentada en el PR después de borrarla.
- [ ] El pull request aparece con estado `Merged`, no solamente `Closed`.
- [ ] La captura del conflicto se hizo antes de resolverlo.
- [ ] El archivo final `docs/criterios_de_calidad.md` tiene una sola línea consensuada, sin marcadores de conflicto.
- [ ] URL del repositorio válida y accesible para el profesor.
- [ ] No se subieron mediciones reales, archivos personales ni credenciales.

**La conexión y las acciones reales de GitHub deben realizarse desde sus cuentas. El archivo ZIP por sí solo no acredita la rúbrica.**
