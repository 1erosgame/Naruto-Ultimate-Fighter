# Naruto Ultimate Fighter

Proyecto Android de lucha 2D inspirado en los juegos de pelea pixel-art de Naruto.

## Motor base

Este proyecto usa **[Anifight](https://github.com/UtkarshDeoli/anifight)** como motor base: un motor Android nativo en C++20 compatible con datos MUGEN 1.0.

El código del motor se obtiene desde su repositorio original durante la compilación. Se conserva su licencia MIT y sus avisos de copyright. Este repositorio contiene nuestra configuración de proyecto y el flujo de compilación; todavía no incluye personajes ni recursos oficiales de Naruto.

## Crear un APK

1. Abrí la pestaña **Actions** de este repositorio.
2. Elegí **Build Android APK**.
3. Tocá **Run workflow** y confirmá.
4. Cuando termine, entrá en la ejecución y descargá el artefacto **Naruto-Ultimate-Fighter-debug-apk**.

El APK inicial será el motor Anifight sin personajes de Naruto personalizados. Luego iremos adaptando el menú, la selección, los escenarios, los controles y las mecánicas del juego.

## Requisitos del dispositivo

Android 7.0 o superior y arquitectura arm64-v8a. El objetivo de prueba es un teléfono Android.

## Recursos

Los personajes, sprites, música y escenarios de terceros deben agregarse únicamente cuando tengamos permiso para usarlos o una licencia que permita su distribución.
