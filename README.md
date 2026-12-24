# Naruto Ultimate Fighter

Proyecto Android de lucha 2D inspirado en los juegos de pelea pixel-art de Naruto.

## Motor base

Este proyecto usa [Anifight](https://github.com/UtkarshDeoli/anifight), un motor Android nativo en C++20 compatible con datos MUGEN 1.0. El código se obtiene desde el repositorio original durante la compilación. Se conserva su licencia MIT y sus avisos de copyright.

El motor original incluye su propio contenido de demostración, no personajes oficiales de Naruto. Los personajes, sprites, música y escenarios de terceros se incorporarán únicamente cuando tengamos permiso o una licencia que permita distribuirlos.

## Compilar el APK

El flujo de GitHub Actions **Build Android APK** descarga Anifight, prepara Android SDK/NDK y ejecuta Gradle para generar un APK de depuración para dispositivos arm64.

1. Abrí la pestaña **Actions**.
2. Entrá en **Build Android APK**.
3. Elegí **Run workflow** si querés iniciar una compilación manual.
4. Al finalizar, descargá **Naruto-Ultimate-Fighter-debug-apk** desde Artifacts.

La primera compilación sirve para validar el motor en el teléfono. Después adaptaremos la interfaz, el roster, los escenarios y las mecánicas del juego.
